"""CNN on Sentinel-2 image patches, and the hybrid that also sees the tabular features.

Two variants, one file, because they differ by a single concatenation and keeping
them together guarantees they are trained and scored identically:

    --variant image    64x64x8 patch  ->  conv stack  ->  head
    --variant hybrid   the same patch embedding, concatenated with the 24 Phase 3
                       tabular features before the head

The hybrid is the interesting one. Patches carry texture and form the tabular
features cannot express; the tabular features carry elevation, land surface
temperature, distances and building heights that simply are not visible in a
single optical scene. If anything is going to beat XGBoost here, it is this.

**The evaluation protocol is imported, not reimplemented.** Same 500 m blocks,
same GroupKFold, same contiguous held-out neighbourhoods as Phase 3. A second
splitter that drifted by one line would quietly invalidate the whole comparison.

**Normalisation is per fold.** Channel means and standard deviations come from
the training rows of each fold only. Computing them once over the whole array
would leak held-out statistics into training — subtly, and in a way that would
flatter exactly the model under test.

**Augmentation is restricted to the eight square symmetries** (90-degree
rotations and flips). Those are meaning-preserving for a nadir satellite patch.
Colour jitter is not: these are physical reflectance values, and perturbing them
would teach the network that a different surface is the same surface.

Usage
-----
    python -m scripts.model.cnn.train_cnn --variant image  --smoke-test
    python -m scripts.model.cnn.train_cnn --variant image
    python -m scripts.model.cnn.train_cnn --variant hybrid
"""

from __future__ import annotations

import argparse
import json
import time

import numpy as np
import pandas as pd
import torch
import torch.nn as nn

from .. import config as cfg
from .. import deep_common as dc
from .. import spatial_cv
from ..prepare_data import load_model_data


# ---------------------------------------------------------------------------
# Model
# ---------------------------------------------------------------------------
class PatchEncoder(nn.Module):
    """Four conv blocks then global average pooling. Deliberately small."""

    def __init__(self, in_channels: int, channels=None, dropout: float = cfg.DROPOUT):
        super().__init__()
        channels = channels or cfg.CNN_CHANNELS
        blocks = []
        previous = in_channels
        for width in channels:
            blocks += [
                nn.Conv2d(previous, width, kernel_size=3, padding=1, bias=False),
                nn.BatchNorm2d(width),
                nn.ReLU(inplace=True),
                nn.MaxPool2d(2),
            ]
            previous = width
        self.features = nn.Sequential(*blocks)
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.project = nn.Sequential(
            nn.Flatten(),
            nn.Dropout(dropout),
            nn.Linear(previous, cfg.CNN_EMBED_DIM),
            nn.ReLU(inplace=True),
        )

    def forward(self, patch: torch.Tensor) -> torch.Tensor:
        return self.project(self.pool(self.features(patch)))


class PatchRegressor(nn.Module):
    """Image-only variant."""

    def __init__(self, in_channels: int, dropout: float = cfg.DROPOUT):
        super().__init__()
        self.encoder = PatchEncoder(in_channels, dropout=dropout)
        self.head = nn.Sequential(
            nn.Dropout(dropout),
            nn.Linear(cfg.CNN_EMBED_DIM, cfg.CNN_HEAD_HIDDEN),
            nn.ReLU(inplace=True),
            nn.Linear(cfg.CNN_HEAD_HIDDEN, 1),
        )

    def forward(self, patch: torch.Tensor) -> torch.Tensor:
        return self.head(self.encoder(patch))


class HybridRegressor(nn.Module):
    """Patch embedding concatenated with the standardised tabular features."""

    def __init__(self, in_channels: int, n_tabular: int, dropout: float = cfg.DROPOUT):
        super().__init__()
        self.encoder = PatchEncoder(in_channels, dropout=dropout)
        self.tabular = nn.Sequential(
            nn.Linear(n_tabular, 64),
            nn.BatchNorm1d(64),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout),
        )
        self.head = nn.Sequential(
            nn.Linear(cfg.CNN_EMBED_DIM + 64, cfg.CNN_HEAD_HIDDEN),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout),
            nn.Linear(cfg.CNN_HEAD_HIDDEN, 1),
        )

    def forward(self, patch: torch.Tensor, tabular: torch.Tensor) -> torch.Tensor:
        return self.head(torch.cat([self.encoder(patch), self.tabular(tabular)], dim=1))


# ---------------------------------------------------------------------------
# Batching
# ---------------------------------------------------------------------------
def augment(batch: torch.Tensor, generator: np.random.Generator) -> torch.Tensor:
    """Random element of the dihedral group — the only meaning-preserving
    transform for a nadir satellite patch."""
    k = int(generator.integers(0, 4))
    if k:
        batch = torch.rot90(batch, k, dims=(2, 3))
    if generator.random() < 0.5:
        batch = torch.flip(batch, dims=(3,))
    if generator.random() < 0.5:
        batch = torch.flip(batch, dims=(2,))
    return batch


def residency(patches_memmap, device: torch.device) -> tuple[torch.Tensor, str]:
    """Get the patch array off the memmap and as close to the compute as it fits.

    Fancy-indexing a 687 MB memmap once per batch is what makes this slow — the
    first attempt spent its time in page faults and float casts with the GPU
    idling at a third utilisation. The whole array is fp16 and fits in 4 GB
    alongside a small model, so it is uploaded once and every batch is then a
    device-side gather.
    """
    array = np.ascontiguousarray(patches_memmap)
    tensor = torch.from_numpy(array)
    if device.type == "cuda":
        try:
            return tensor.to(device), "gpu"
        except torch.cuda.OutOfMemoryError:
            torch.cuda.empty_cache()
            return tensor.pin_memory(), "cpu-pinned"
    return tensor, "cpu"


def make_batcher(patches, tabular, targets, indices, *, batch_size, shuffle,
                 augmentation, use_tabular, generator, mean, std, device):
    """Return a callable yielding (inputs, target) batches for one split.

    `patches` is a torch tensor (on GPU when it fits), so slicing, casting,
    normalising and augmenting all happen where the model already is.
    """
    index_tensor = torch.from_numpy(np.asarray(indices)).to(patches.device)
    tabular_tensor = torch.from_numpy(tabular.astype("float32")).to(device)
    target_tensor = torch.from_numpy(targets.astype("float32"))
    mean = mean.to(patches.device)
    std = std.to(patches.device)

    def batches():
        order = index_tensor
        if shuffle:
            order = index_tensor[torch.randperm(len(index_tensor), device=index_tensor.device)]
        for start in range(0, len(order), batch_size):
            chunk = order[start:start + batch_size]
            if len(chunk) < 2 and shuffle:
                continue  # BatchNorm needs at least two rows in training
            x = patches.index_select(0, chunk).float()
            x = (x - mean) / std
            if augmentation:
                x = augment(x, generator)
            cpu_chunk = chunk.cpu()
            y = target_tensor.index_select(0, cpu_chunk)
            if use_tabular:
                t = tabular_tensor.index_select(0, chunk.to(device))
                yield (x.to(device, non_blocking=True), t), y
            else:
                yield (x.to(device, non_blocking=True),), y

    return batches


def fold_normaliser(patches: torch.Tensor, train_indices) -> tuple[torch.Tensor, torch.Tensor]:
    """Per-channel mean/std from the training rows of this fold only."""
    sample = np.asarray(train_indices)
    if len(sample) > 3000:   # 3k patches is ample for a channel mean
        sample = np.random.default_rng(cfg.RANDOM_SEED).choice(sample, 3000, replace=False)
    idx = torch.from_numpy(np.sort(sample)).to(patches.device)
    block = patches.index_select(0, idx).float()
    mean = block.mean(dim=(0, 2, 3), keepdim=True)
    std = block.std(dim=(0, 2, 3), keepdim=True) + 1e-6
    return mean, std


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=["image", "hybrid"], default="image")
    parser.add_argument("--smoke-test", action="store_true",
                        help=f"{cfg.SMOKE_SAMPLES} samples, {cfg.SMOKE_EPOCHS} epochs")
    parser.add_argument("--batch-size", type=int, default=cfg.BATCH_SIZE)
    args = parser.parse_args()

    if not cfg.PATCH_ARRAY.exists():
        raise SystemExit("patches not found — run "
                         "`python -m scripts.model.cnn.extract_patches` first.")

    dc.set_seed()
    device = dc.pick_device()
    generator = np.random.default_rng(cfg.RANDOM_SEED)

    frame, features, prep = load_model_data(verbose=False)
    target_std = prep["target_std"]
    patches_raw = np.load(cfg.PATCH_ARRAY, mmap_mode="r")
    meta = json.loads(cfg.PATCH_META.read_text(encoding="utf-8"))

    if len(patches_raw) != len(frame):
        raise SystemExit(f"patch array has {len(patches_raw):,} rows but model_data.csv has "
                         f"{len(frame):,} — re-run extract_patches.")

    patches, where = residency(patches_raw, device)
    print(f"Patch tensor resident on {where} "
          f"({patches.element_size() * patches.nelement() / 1e6:.0f} MB, "
          f"{patches.dtype})")

    y = frame[cfg.TARGET].to_numpy(dtype="float64")
    tabular_raw = frame[features].to_numpy(dtype="float64")
    blocks = spatial_cv.assign_blocks(frame["Latitude"].to_numpy(),
                                      frame["Longitude"].to_numpy())

    smoke = args.smoke_test
    if smoke:
        keep = np.sort(generator.choice(len(frame), cfg.SMOKE_SAMPLES, replace=False))
        print(f"SMOKE TEST — {len(keep)} samples, {cfg.SMOKE_EPOCHS} epochs\n")
    else:
        keep = np.arange(len(frame))

    epochs = cfg.SMOKE_EPOCHS if smoke else cfg.EPOCHS
    patience = 1 if smoke else cfg.EARLY_STOPPING_PATIENCE
    use_tabular = args.variant == "hybrid"
    n_channels = patches.shape[1]

    print(f"Variant: {args.variant}  |  patches {patches.shape[1]}x{patches.shape[2]}"
          f"x{patches.shape[3]} ({meta['footprint_m']} m)  |  batch {args.batch_size}  "
          f"|  AMP {cfg.USE_AMP}")

    def build():
        if use_tabular:
            return HybridRegressor(n_channels, len(features))
        return PatchRegressor(n_channels)

    n_params = dc.count_parameters(build())
    print(f"Parameters: {n_params:,}\n")

    started = time.time()
    results: dict = {}

    # ---- the two protocols -------------------------------------------------
    for protocol in ("spatial", "random"):
        if smoke and protocol == "random":
            continue
        sub_blocks = blocks[keep]
        if protocol == "spatial":
            folds = spatial_cv.spatial_folds(sub_blocks, cfg.N_FOLDS)
        else:
            folds = spatial_cv.random_folds(len(keep), cfg.N_FOLDS)

        per_fold = []
        oof = np.full(len(keep), np.nan)
        print(f"[{protocol} {cfg.N_FOLDS}-fold]")

        for fold_number, (train_local, test_local) in enumerate(folds):
            train_idx = keep[train_local]
            test_idx = keep[test_local]

            mean, std = fold_normaliser(patches, train_idx)
            # Tabular standardisation also fitted on this fold's training rows.
            t_mean = tabular_raw[train_idx].mean(axis=0)
            t_std = tabular_raw[train_idx].std(axis=0) + 1e-9
            tabular = (tabular_raw - t_mean) / t_std
            # The target sits at ~1.0 with a standard deviation of ~0.016, so a
            # freshly initialised network starts a thousand standard deviations
            # away and burns its capacity travelling to the offset. Standardise
            # it on the training rows, then invert before scoring.
            y_mean, y_std = y[train_idx].mean(), y[train_idx].std() + 1e-12
            y_scaled = (y - y_mean) / y_std

            # A small inner validation slice, carved out by block so it stays
            # spatially honest, drives early stopping.
            inner_blocks = blocks[train_idx]
            unique = np.unique(inner_blocks)
            val_blocks = set(generator.choice(unique, max(1, len(unique) // 6),
                                              replace=False).tolist())
            is_val = np.isin(inner_blocks, list(val_blocks))
            fit_idx, val_idx = train_idx[~is_val], train_idx[is_val]
            if len(val_idx) < 2:
                fit_idx, val_idx = train_idx, test_idx

            model = build()
            train_batches = make_batcher(
                patches, tabular, y_scaled, fit_idx, batch_size=args.batch_size,
                shuffle=True, augmentation=True, use_tabular=use_tabular,
                generator=generator, mean=mean, std=std, device=device)
            val_batches = make_batcher(
                patches, tabular, y_scaled, val_idx, batch_size=args.batch_size,
                shuffle=False, augmentation=False, use_tabular=use_tabular,
                generator=generator, mean=mean, std=std, device=device)
            test_batches = make_batcher(
                patches, tabular, y_scaled, test_idx, batch_size=args.batch_size,
                shuffle=False, augmentation=False, use_tabular=use_tabular,
                generator=generator, mean=mean, std=std, device=device)

            model, info = dc.train_one_fold(
                model, train_batches, val_batches, device, epochs, patience,
                verbose=smoke)
            prediction, _ = dc.predict(model, test_batches, device)
            prediction = prediction * y_std + y_mean      # back to index units
            truth = y[test_idx]
            oof[test_local] = prediction
            scores = dc.metrics(truth, prediction, target_std)
            per_fold.append(scores)
            print(f"  fold {fold_number + 1}: RMSE {scores['rmse']:.6f} "
                  f"({scores['rmse_pct_of_std']:5.1f}% of std)  R2 {scores['r2']:+.4f}  "
                  f"[{info['epochs_run']} epochs, best {info['best_epoch']}]")

        pooled = dc.metrics(y[keep], oof, target_std)
        pooled.update(dc.summarise_folds(per_fold))
        results[protocol] = pooled
        print(f"  pooled: RMSE {pooled['rmse']:.6f}  R2 {pooled['r2']:+.4f}  "
              f"(fold R2 spread ±{pooled['r2_std']:.4f})\n")

        if protocol == "spatial" and not smoke:
            np.save(cfg.PATCHES_DIR / f"oof_{args.variant}.npy", oof)

    # ---- held-out neighbourhoods, scored once ------------------------------
    if not smoke:
        train_idx, holdout_idx = spatial_cv.spatial_holdout(blocks)
        mean, std = fold_normaliser(patches, train_idx)
        t_mean = tabular_raw[train_idx].mean(axis=0)
        t_std = tabular_raw[train_idx].std(axis=0) + 1e-9
        tabular = (tabular_raw - t_mean) / t_std
        y_mean, y_std = y[train_idx].mean(), y[train_idx].std() + 1e-12
        y_scaled = (y - y_mean) / y_std

        inner = blocks[train_idx]
        unique = np.unique(inner)
        val_blocks = set(generator.choice(unique, max(1, len(unique) // 6),
                                          replace=False).tolist())
        is_val = np.isin(inner, list(val_blocks))
        fit_idx, val_idx = train_idx[~is_val], train_idx[is_val]

        model = build()
        model, info = dc.train_one_fold(
            model,
            make_batcher(patches, tabular, y_scaled, fit_idx, batch_size=args.batch_size,
                         shuffle=True, augmentation=True, use_tabular=use_tabular,
                         generator=generator, mean=mean, std=std, device=device),
            make_batcher(patches, tabular, y_scaled, val_idx, batch_size=args.batch_size,
                         shuffle=False, augmentation=False, use_tabular=use_tabular,
                         generator=generator, mean=mean, std=std, device=device),
            device, epochs, patience)
        prediction, _ = dc.predict(
            model, make_batcher(patches, tabular, y_scaled, holdout_idx,
                                batch_size=args.batch_size, shuffle=False,
                                augmentation=False, use_tabular=use_tabular,
                                generator=generator, mean=mean, std=std, device=device), device)
        prediction = prediction * y_std + y_mean
        holdout = dc.metrics(y[holdout_idx], prediction, target_std)
        results["spatial_holdout"] = holdout
        print(f"Held-out neighbourhoods ({len(holdout_idx):,} points): "
              f"RMSE {holdout['rmse']:.6f} ({holdout['rmse_pct_of_std']:.1f}% of std)  "
              f"R2 {holdout['r2']:+.4f}")

        torch.save({"state_dict": model.state_dict(), "variant": args.variant,
                    "in_channels": n_channels, "n_tabular": len(features)},
                   cfg.MODELS_DIR / f"cnn_{args.variant}.pt")

    runtime = time.time() - started
    payload = {
        "model": f"cnn_{args.variant}",
        "params": n_params,
        "train_seconds": round(runtime, 1),
        "device": str(device),
        "vram": dc.vram_report(),
        "batch_size": args.batch_size,
        "epochs_max": epochs,
        "patch_size_px": meta["patch_size_px"],
        "channels": meta["channels"],
        "smoke_test": smoke,
        "results": results,
    }
    if smoke:
        print(f"\nSmoke test finished in {runtime:.1f}s — pipeline works end to end.")
        print(json.dumps(dc.vram_report(), indent=2))
    else:
        dc.save_result(f"cnn_{args.variant}", payload)
        print(f"Runtime {runtime:.1f}s")
        print(json.dumps(dc.vram_report(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
