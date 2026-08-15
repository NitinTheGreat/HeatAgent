"""GraphSAGE on the spatial k-NN graph, under the Phase 3 spatial protocol.

Uses PyTorch Geometric's `SAGEConv` when it is importable, and otherwise falls
back to an equivalent mean-aggregation layer written in plain PyTorch. The
fallback is not a stub — it is the same operation, `W_self·x + W_neigh·mean(x_j
for j in N(i))` — so the experiment runs and the result is meaningful either
way. Which path was taken is recorded in the results file, because it belongs in
the report.

**The honesty check this phase turns on.** A graph model gets to look at its
neighbours, and on a dense traverse a test node's neighbours are metres away.
Spatial cross-validation separates *folds*, not *edges*. So every score here is
reported twice:

    full        the graph as built, cross-boundary edges intact
    severed     edges between training and test nodes deleted at evaluation time

If those two numbers differ materially, the graph was quietly undoing the
spatial split and the "full" figure is not comparable to the Phase 3 baselines.

Usage
-----
    python -m scripts.model.gnn.train_gnn --smoke-test
    python -m scripts.model.gnn.train_gnn
"""

from __future__ import annotations

import argparse
import json
import time

import numpy as np
import torch
import torch.nn as nn

from .. import config as cfg
from .. import deep_common as dc
from .. import spatial_cv

try:
    from torch_geometric.nn import SAGEConv  # type: ignore
    HAVE_PYG = True
except Exception:
    SAGEConv = None
    HAVE_PYG = False


# ---------------------------------------------------------------------------
# Fallback layer — mean-aggregation GraphSAGE without PyTorch Geometric
# ---------------------------------------------------------------------------
class MeanSAGEConv(nn.Module):
    """h_i' = W_self h_i + W_neigh * mean_{j in N(i)} h_j"""

    def __init__(self, in_dim: int, out_dim: int):
        super().__init__()
        self.self_linear = nn.Linear(in_dim, out_dim)
        self.neigh_linear = nn.Linear(in_dim, out_dim, bias=False)

    def forward(self, x: torch.Tensor, edge_index: torch.Tensor) -> torch.Tensor:
        source, target = edge_index[0], edge_index[1]
        gathered = x.index_select(0, source)

        summed = torch.zeros_like(x)
        summed.index_add_(0, target, gathered)

        counts = torch.zeros(x.size(0), device=x.device, dtype=x.dtype)
        counts.index_add_(0, target, torch.ones_like(source, dtype=x.dtype))
        counts = counts.clamp(min=1.0).unsqueeze(-1)

        return self.self_linear(x) + self.neigh_linear(summed / counts)


class GraphRegressor(nn.Module):
    def __init__(self, in_dim: int, hidden: int = cfg.GNN_HIDDEN_DIM,
                 layers: int = cfg.GNN_LAYERS, dropout: float = cfg.DROPOUT):
        super().__init__()
        make = (lambda i, o: SAGEConv(i, o)) if HAVE_PYG else (lambda i, o: MeanSAGEConv(i, o))
        self.convs = nn.ModuleList()
        self.norms = nn.ModuleList()
        previous = in_dim
        for _ in range(layers):
            self.convs.append(make(previous, hidden))
            self.norms.append(nn.BatchNorm1d(hidden))
            previous = hidden
        self.dropout = nn.Dropout(dropout)
        self.head = nn.Sequential(
            nn.Linear(hidden, hidden // 2),
            nn.ReLU(inplace=True),
            nn.Dropout(dropout),
            nn.Linear(hidden // 2, 1),
        )

    def forward(self, x: torch.Tensor, edge_index: torch.Tensor) -> torch.Tensor:
        for conv, norm in zip(self.convs, self.norms):
            x = torch.relu(norm(conv(x, edge_index)))
            x = self.dropout(x)
        return self.head(x)


# ---------------------------------------------------------------------------
# Full-graph training. 10k nodes fits comfortably in 4 GB, so no sampling.
# ---------------------------------------------------------------------------
def sever_edges(edge_index: np.ndarray, train_idx: np.ndarray,
                test_idx: np.ndarray) -> np.ndarray:
    """Drop every edge whose endpoints straddle the train/test split."""
    membership = np.full(edge_index.max() + 1, -1, dtype=np.int8)
    membership[train_idx] = 0
    membership[test_idx] = 1
    a, b = membership[edge_index[0]], membership[edge_index[1]]
    keep = ~((a != b) & (a >= 0) & (b >= 0))
    return edge_index[:, keep]


def run_split(x_all, y_all, edge_index, train_idx, val_idx, test_idx,
              device, epochs, patience, target_std, verbose=False):
    """Train on one split; return (metrics_full, metrics_severed, info, predictions).

    The target is standardised on the training rows before fitting and inverted
    afterwards: it sits at ~1.0 with a standard deviation of ~0.016, so a freshly
    initialised network would otherwise spend its whole budget travelling to the
    offset instead of learning the signal.
    """
    y_mean = float(y_all[train_idx].mean())
    y_sd = float(y_all[train_idx].std()) + 1e-12
    y_scaled = ((y_all - y_mean) / y_sd).astype("float32")

    model = GraphRegressor(x_all.shape[1]).to(device)
    optimiser = torch.optim.AdamW(model.parameters(), lr=cfg.LEARNING_RATE,
                                  weight_decay=cfg.WEIGHT_DECAY)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimiser, T_max=epochs)
    loss_fn = nn.MSELoss()

    x = torch.from_numpy(x_all).to(device)
    y = torch.from_numpy(y_scaled).to(device)
    ei_full = torch.from_numpy(edge_index).to(device)
    # Training must never aggregate from the test rows either.
    ei_train = torch.from_numpy(sever_edges(edge_index, train_idx, test_idx)).to(device)

    tr = torch.from_numpy(np.asarray(train_idx)).long().to(device)
    va = torch.from_numpy(np.asarray(val_idx)).long().to(device)
    te = torch.from_numpy(np.asarray(test_idx)).long().to(device)

    best, best_state, best_epoch = float("inf"), None, -1
    for epoch in range(epochs):
        model.train()
        optimiser.zero_grad(set_to_none=True)
        out = model(x, ei_train).squeeze(-1)
        loss = loss_fn(out[tr], y[tr])
        loss.backward()
        optimiser.step()
        scheduler.step()

        model.eval()
        with torch.no_grad():
            val_pred = model(x, ei_train).squeeze(-1)[va]
            val_rmse = float(torch.sqrt(torch.mean((val_pred - y[va]) ** 2)))
        if val_rmse < best - 1e-7:
            best, best_epoch = val_rmse, epoch
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
        elif epoch - best_epoch >= patience:
            break
        if verbose and epoch % 20 == 0:
            print(f"      epoch {epoch:3d}  train MSE {float(loss):.8f}  "
                  f"val RMSE {val_rmse:.6f}")

    if best_state is not None:
        model.load_state_dict(best_state)
    model.eval()

    with torch.no_grad():
        pred_full = model(x, ei_full).squeeze(-1)[te].float().cpu().numpy()
        ei_sev = torch.from_numpy(sever_edges(edge_index, train_idx, test_idx)).to(device)
        pred_sev = model(x, ei_sev).squeeze(-1)[te].float().cpu().numpy()

    pred_full = pred_full * y_sd + y_mean       # back to index units
    pred_sev = pred_sev * y_sd + y_mean
    truth = y_all[np.asarray(test_idx)]
    return (dc.metrics(truth, pred_full, target_std),
            dc.metrics(truth, pred_sev, target_std),
            {"best_epoch": best_epoch, "best_val_rmse": best},
            pred_full)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke-test", action="store_true")
    args = parser.parse_args()

    if not cfg.GRAPH_PATH.exists():
        raise SystemExit("graph not found — run "
                         "`python -m scripts.model.gnn.build_graph` first.")

    dc.set_seed()
    device = dc.pick_device()
    print(f"Message passing: {'PyTorch Geometric SAGEConv' if HAVE_PYG else 'built-in mean-aggregation fallback'}")

    data = np.load(cfg.GRAPH_PATH)
    features = data["node_features"].astype("float32")
    y = data["target"].astype("float32")
    edge_index = data["edge_index"]
    blocks = data["blocks"]
    target_std = float(np.std(y.astype("float64"), ddof=1))

    epochs = cfg.SMOKE_EPOCHS if args.smoke_test else max(cfg.EPOCHS * 4, 200)
    patience = 1 if args.smoke_test else 40
    if args.smoke_test:
        print(f"SMOKE TEST — {cfg.SMOKE_EPOCHS} epochs on the full graph\n")

    print(f"Nodes {len(y):,}  edges {edge_index.shape[1]:,}  "
          f"features {features.shape[1]}")
    n_params = dc.count_parameters(GraphRegressor(features.shape[1]))
    print(f"Parameters: {n_params:,}\n")

    generator = np.random.default_rng(cfg.RANDOM_SEED)
    started = time.time()
    results: dict = {}

    for protocol in ("spatial", "random"):
        if args.smoke_test and protocol == "random":
            continue
        folds = (spatial_cv.spatial_folds(blocks, cfg.N_FOLDS) if protocol == "spatial"
                 else spatial_cv.random_folds(len(y), cfg.N_FOLDS))
        per_fold_full, per_fold_sev = [], []
        oof = np.full(len(y), np.nan)
        print(f"[{protocol} {cfg.N_FOLDS}-fold]")

        for i, (train_idx, test_idx) in enumerate(folds):
            # Standardise on this fold's training rows only.
            mean = features[train_idx].mean(axis=0)
            std = features[train_idx].std(axis=0) + 1e-9
            x_all = (features - mean) / std

            inner = blocks[train_idx]
            unique = np.unique(inner)
            val_blocks = set(generator.choice(unique, max(1, len(unique) // 6),
                                              replace=False).tolist())
            is_val = np.isin(inner, list(val_blocks))
            fit_idx, val_idx = train_idx[~is_val], train_idx[is_val]
            if len(val_idx) < 2:
                fit_idx, val_idx = train_idx, test_idx

            full, severed, info, pred = run_split(
                x_all, y, edge_index, fit_idx, val_idx, test_idx,
                device, epochs, patience, target_std, verbose=args.smoke_test)
            oof[test_idx] = pred
            per_fold_full.append(full)
            per_fold_sev.append(severed)
            print(f"  fold {i + 1}: full RMSE {full['rmse']:.6f} R2 {full['r2']:+.4f}  |  "
                  f"severed RMSE {severed['rmse']:.6f} R2 {severed['r2']:+.4f}  "
                  f"[{info['best_epoch']} epochs]")

        pooled = dc.metrics(y, oof, target_std)
        pooled.update(dc.summarise_folds(per_fold_full))
        pooled["severed"] = dc.summarise_folds(per_fold_sev)
        results[protocol] = pooled
        print(f"  pooled: RMSE {pooled['rmse']:.6f}  R2 {pooled['r2']:+.4f}  "
              f"(fold spread ±{pooled['r2_std']:.4f})")
        print(f"  severed-edge mean R2 {pooled['severed']['r2_mean']:+.4f} "
              f"(vs full {pooled['r2_mean']:+.4f})\n")

        if protocol == "spatial" and not args.smoke_test:
            np.save(cfg.PATCHES_DIR / "oof_gnn.npy", oof)

    if not args.smoke_test:
        train_idx, holdout_idx = spatial_cv.spatial_holdout(blocks)
        mean = features[train_idx].mean(axis=0)
        std = features[train_idx].std(axis=0) + 1e-9
        x_all = (features - mean) / std

        inner = blocks[train_idx]
        unique = np.unique(inner)
        val_blocks = set(generator.choice(unique, max(1, len(unique) // 6),
                                          replace=False).tolist())
        is_val = np.isin(inner, list(val_blocks))
        full, severed, info, _ = run_split(
            x_all, y, edge_index, train_idx[~is_val], train_idx[is_val], holdout_idx,
            device, epochs, patience, target_std)
        results["spatial_holdout"] = full
        results["spatial_holdout_severed"] = severed
        print(f"Held-out neighbourhoods ({len(holdout_idx):,} points): "
              f"full R2 {full['r2']:+.4f}  |  severed R2 {severed['r2']:+.4f}")

    runtime = time.time() - started
    payload = {
        "model": "gnn",
        "backend": "torch_geometric" if HAVE_PYG else "builtin_mean_sage",
        "params": n_params,
        "train_seconds": round(runtime, 1),
        "device": str(device),
        "vram": dc.vram_report(),
        "k": cfg.GNN_K_NEIGHBOURS,
        "max_edge_distance_m": cfg.GNN_MAX_EDGE_DISTANCE_M,
        "layers": cfg.GNN_LAYERS,
        "hidden_dim": cfg.GNN_HIDDEN_DIM,
        "smoke_test": args.smoke_test,
        "results": results,
    }
    if args.smoke_test:
        print(f"\nSmoke test finished in {runtime:.1f}s — pipeline works end to end.")
    else:
        dc.save_result("gnn", payload)
        print(f"Runtime {runtime:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
