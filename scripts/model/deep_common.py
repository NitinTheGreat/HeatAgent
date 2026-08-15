"""Shared plumbing for the Phase 4 deep models.

Everything here exists to keep the CNN, the hybrid CNN and the GNN on exactly
the same evaluation footing as the Phase 3 baselines. The spatial splitter is
imported from `scripts.model.spatial_cv` rather than reimplemented — a second
splitter that drifted by one line would silently invalidate the comparison this
whole phase exists to make.
"""

from __future__ import annotations

import json
import time

import numpy as np
import torch

from . import config as cfg


# ---------------------------------------------------------------------------
# Device
# ---------------------------------------------------------------------------
def pick_device(verbose: bool = True) -> torch.device:
    """CUDA when available, CPU otherwise. Always says which, and why."""
    if torch.cuda.is_available():
        device = torch.device("cuda")
        properties = torch.cuda.get_device_properties(0)
        if verbose:
            print(f"Device: CUDA — {properties.name}, "
                  f"{properties.total_memory / 1e9:.1f} GB VRAM, "
                  f"torch {torch.__version__}")
        return device
    device = torch.device("cpu")
    if verbose:
        print(f"Device: CPU (CUDA unavailable) — torch {torch.__version__}. "
              "Training will be slower but results are identical.")
    return device


def vram_report() -> dict:
    if not torch.cuda.is_available():
        return {"device": "cpu"}
    return {
        "device": torch.cuda.get_device_name(0),
        "total_gb": round(torch.cuda.get_device_properties(0).total_memory / 1e9, 2),
        "peak_allocated_gb": round(torch.cuda.max_memory_allocated() / 1e9, 3),
        "peak_reserved_gb": round(torch.cuda.max_memory_reserved() / 1e9, 3),
    }


def set_seed(seed: int = cfg.RANDOM_SEED) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


# ---------------------------------------------------------------------------
# Metrics — identical definitions to scripts/model/train_baseline.py
# ---------------------------------------------------------------------------
def metrics(y_true: np.ndarray, y_pred: np.ndarray, target_std: float) -> dict:
    residual = np.asarray(y_pred, dtype="float64") - np.asarray(y_true, dtype="float64")
    rmse = float(np.sqrt(np.mean(residual ** 2)))
    mae = float(np.mean(np.abs(residual)))
    ss_res = float(np.sum(residual ** 2))
    ss_tot = float(np.sum((y_true - np.mean(y_true)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    return {
        "rmse": rmse,
        "mae": mae,
        "r2": float(r2),
        "rmse_pct_of_std": float(rmse / target_std * 100),
        "mae_pct_of_std": float(mae / target_std * 100),
        "n": int(len(y_true)),
    }


def summarise_folds(per_fold: list[dict]) -> dict:
    """Mean and spread across folds. The spread is what decides whether a
    difference between two models is real or noise, so it is never dropped."""
    keys = ("rmse", "mae", "r2")
    out = {f"{k}_mean": float(np.mean([f[k] for f in per_fold])) for k in keys}
    out.update({f"{k}_std": float(np.std([f[k] for f in per_fold])) for k in keys})
    out["per_fold_r2"] = [round(f["r2"], 4) for f in per_fold]
    out["per_fold_rmse"] = [round(f["rmse"], 6) for f in per_fold]
    return out


def count_parameters(model: torch.nn.Module) -> int:
    return int(sum(p.numel() for p in model.parameters() if p.requires_grad))


# ---------------------------------------------------------------------------
# Training loop shared by every deep model here
# ---------------------------------------------------------------------------
def train_one_fold(
    model: torch.nn.Module,
    train_batches,
    val_batches,
    device: torch.device,
    epochs: int,
    patience: int,
    lr: float = cfg.LEARNING_RATE,
    weight_decay: float = cfg.WEIGHT_DECAY,
    use_amp: bool = cfg.USE_AMP,
    verbose: bool = False,
) -> tuple[torch.nn.Module, dict]:
    """Fit with early stopping on validation RMSE; return the best weights.

    `train_batches` / `val_batches` are callables returning an iterable of
    (inputs, target) tuples, where inputs is a tuple of tensors. That indirection
    lets the CNN, the hybrid and the GNN share this loop despite feeding quite
    different things through it.
    """
    model.to(device)
    optimiser = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimiser, T_max=epochs)
    scaler = torch.amp.GradScaler("cuda", enabled=use_amp and device.type == "cuda")
    loss_fn = torch.nn.MSELoss()

    best_rmse = float("inf")
    best_state = None
    best_epoch = -1
    history = []

    for epoch in range(epochs):
        model.train()
        total, seen = 0.0, 0
        for inputs, target in train_batches():
            inputs = tuple(t.to(device, non_blocking=True) for t in inputs)
            target = target.to(device, non_blocking=True)
            optimiser.zero_grad(set_to_none=True)
            with torch.amp.autocast("cuda", enabled=use_amp and device.type == "cuda"):
                prediction = model(*inputs).squeeze(-1)
                loss = loss_fn(prediction, target)
            scaler.scale(loss).backward()
            scaler.step(optimiser)
            scaler.update()
            total += float(loss.detach()) * len(target)
            seen += len(target)
        scheduler.step()

        val_pred, val_true = predict(model, val_batches, device, use_amp)
        val_rmse = float(np.sqrt(np.mean((val_pred - val_true) ** 2)))
        history.append({"epoch": epoch, "train_mse": total / max(seen, 1), "val_rmse": val_rmse})

        if val_rmse < best_rmse - 1e-7:
            best_rmse = val_rmse
            best_epoch = epoch
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        elif epoch - best_epoch >= patience:
            if verbose:
                print(f"      early stop at epoch {epoch} (best {best_epoch}, "
                      f"val RMSE {best_rmse:.6f})")
            break

        if verbose and (epoch % 10 == 0 or epoch == epochs - 1):
            print(f"      epoch {epoch:3d}  train MSE {total / max(seen, 1):.8f}  "
                  f"val RMSE {val_rmse:.6f}")

    if best_state is not None:
        model.load_state_dict(best_state)
    return model, {"best_epoch": best_epoch, "best_val_rmse": best_rmse,
                   "epochs_run": len(history)}


@torch.no_grad()
def predict(model: torch.nn.Module, batches, device: torch.device,
            use_amp: bool = cfg.USE_AMP) -> tuple[np.ndarray, np.ndarray]:
    model.eval()
    predictions, targets = [], []
    for inputs, target in batches():
        inputs = tuple(t.to(device, non_blocking=True) for t in inputs)
        with torch.amp.autocast("cuda", enabled=use_amp and device.type == "cuda"):
            out = model(*inputs).squeeze(-1)
        predictions.append(out.float().cpu().numpy())
        targets.append(target.numpy())
    return np.concatenate(predictions), np.concatenate(targets)


# ---------------------------------------------------------------------------
# Results file — every deep model appends into one JSON
# ---------------------------------------------------------------------------
def save_result(name: str, payload: dict) -> None:
    existing = {}
    if cfg.DEEP_RESULTS_JSON.exists():
        try:
            existing = json.loads(cfg.DEEP_RESULTS_JSON.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = {}
    payload["saved"] = time.strftime("%Y-%m-%d %H:%M")
    existing[name] = payload
    cfg.DEEP_RESULTS_JSON.parent.mkdir(parents=True, exist_ok=True)
    cfg.DEEP_RESULTS_JSON.write_text(json.dumps(existing, indent=2), encoding="utf-8")
    print(f"Saved results for '{name}' to "
          f"{cfg.DEEP_RESULTS_JSON.relative_to(cfg.REPO_ROOT).as_posix()}")
