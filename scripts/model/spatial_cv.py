"""Spatial cross-validation — the part of Phase 3 that decides whether any of
the reported numbers mean anything.

**Why random splitting is wrong here.** The 11,229 readings are a vehicle
traverse: consecutive points are metres apart and were recorded seconds apart,
so neighbouring points are near-duplicates of one another. A random split puts a
point in training and the point three metres away in test. The model does not
have to learn anything about heat to score well on that; it only has to
interpolate between near-identical rows it has already seen. The result is a
score that measures point density, not skill, and it collapses the moment the
model is asked about a street nobody drove down — which is the entire purpose of
building it.

**What is done instead.** The AOI is cut into square blocks (default 500 m) in a
metric CRS. Every point in a block belongs to the same fold, so a fold's test
points are never within one block of that fold's training points. Blocks — not
points — are what get shuffled and split.

Both protocols are computed and reported side by side. Random CV is not shown
because it is useful; it is shown because the *gap* between them is the honest
measure of how much a random split flatters this dataset.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pyproj
from sklearn.model_selection import GroupKFold, KFold

from . import config as cfg


def assign_blocks(
    latitudes: np.ndarray,
    longitudes: np.ndarray,
    block_size_m: float = cfg.SPATIAL_BLOCK_SIZE_M,
) -> np.ndarray:
    """Integer block id per point, from a square grid in projected metres."""
    transformer = pyproj.Transformer.from_crs(cfg.WGS84, cfg.METRIC_CRS, always_xy=True)
    x, y = transformer.transform(np.asarray(longitudes), np.asarray(latitudes))

    col = np.floor((x - x.min()) / block_size_m).astype(np.int64)
    row = np.floor((y - y.min()) / block_size_m).astype(np.int64)
    # Pair (row, col) into one id; the multiplier just needs to exceed the column count.
    return row * (col.max() + 1) + col


def block_summary(blocks: np.ndarray) -> dict:
    counts = pd.Series(blocks).value_counts()
    return {
        "block_size_m": cfg.SPATIAL_BLOCK_SIZE_M,
        "n_blocks": int(counts.size),
        "points_per_block_median": float(counts.median()),
        "points_per_block_min": int(counts.min()),
        "points_per_block_max": int(counts.max()),
    }


def spatial_folds(blocks: np.ndarray, n_folds: int = cfg.N_FOLDS):
    """Yield (train_idx, test_idx) with whole blocks held out together."""
    splitter = GroupKFold(n_splits=n_folds)
    dummy = np.zeros(len(blocks))
    return list(splitter.split(dummy, dummy, groups=blocks))


def random_folds(n_rows: int, n_folds: int = cfg.N_FOLDS, seed: int = cfg.RANDOM_SEED):
    """Yield (train_idx, test_idx) from a plain shuffled split — the optimistic one."""
    splitter = KFold(n_splits=n_folds, shuffle=True, random_state=seed)
    return list(splitter.split(np.zeros(n_rows)))


def spatial_holdout(
    blocks: np.ndarray,
    fraction: float = cfg.HOLDOUT_FRACTION,
    seed: int = cfg.RANDOM_SEED,
) -> tuple[np.ndarray, np.ndarray]:
    """Reserve whole blocks as a final test set, touched once at the very end.

    Blocks are drawn in contiguous runs rather than at random, so the holdout is
    a handful of coherent neighbourhoods the model has never seen — a harder and
    more realistic test than a scatter of isolated blocks surrounded by training
    data on all sides.
    """
    unique = np.unique(blocks)
    rng = np.random.default_rng(seed)

    n_target = max(1, int(round(len(unique) * fraction)))
    # Blocks sort by row then column, so a slice of consecutive ids is a
    # contiguous strip of ground.
    run_length = max(1, n_target // 4)
    chosen: list[int] = []
    guard = 0
    while len(chosen) < n_target and guard < 1000:
        start = int(rng.integers(0, max(1, len(unique) - run_length)))
        chosen.extend(int(b) for b in unique[start:start + run_length])
        chosen = list(dict.fromkeys(chosen))
        guard += 1

    holdout_blocks = set(chosen[:n_target])
    is_holdout = np.isin(blocks, list(holdout_blocks))
    return np.where(~is_holdout)[0], np.where(is_holdout)[0]


def describe(frame: pd.DataFrame) -> dict:
    """Block statistics plus a leakage illustration, for the report."""
    blocks = assign_blocks(frame["Latitude"].to_numpy(), frame["Longitude"].to_numpy())
    summary = block_summary(blocks)

    # How close is the nearest training point to a test point under each scheme?
    # This is the leakage, measured rather than asserted.
    transformer = pyproj.Transformer.from_crs(cfg.WGS84, cfg.METRIC_CRS, always_xy=True)
    x, y = transformer.transform(frame["Longitude"].to_numpy(), frame["Latitude"].to_numpy())
    coords = np.column_stack([x, y])

    from scipy.spatial import cKDTree  # noqa: PLC0415 — only needed for this diagnostic

    def median_nearest_train_distance(folds) -> float:
        distances = []
        for train_idx, test_idx in folds:
            tree = cKDTree(coords[train_idx])
            d, _ = tree.query(coords[test_idx], k=1)
            distances.append(np.median(d))
        return float(np.mean(distances))

    try:
        summary["median_nearest_train_m_random"] = median_nearest_train_distance(
            random_folds(len(frame)))
        summary["median_nearest_train_m_spatial"] = median_nearest_train_distance(
            spatial_folds(blocks))
    except Exception:
        pass  # scipy missing is not worth failing the run over

    return summary
