"""Turn the Phase 2 feature matrix into a modelling table.

Two decisions worth stating up front.

**Rows with any NaN feature are dropped, not imputed.** The NaNs are not random:
they are the Sentinel-2 pixels a cloud sat on, so they cluster in space. Imputing
them would invent optical measurements for places that were under cloud, and the
invented values would carry into every score in this phase. Dropping is honest and
costs about 6.6% of the rows. Imputation can be revisited in a later phase, where
it can be compared against this baseline rather than silently replacing it.

**Latitude and longitude are not features.** They are kept alongside for spatial
splitting and mapping, and never handed to a model. A tree given coordinates on a
dense traverse learns "this corner of the Bronx reads 1.03" — which scores well and
generalises nowhere. The EY challenge rules prohibit them for the same reason.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from . import config as cfg


def feature_columns(frame: pd.DataFrame) -> list[str]:
    """Every engineered column, in file order, minus the excluded ones."""
    return [c for c in frame.columns if c not in cfg.EXCLUDED_FROM_FEATURES]


def load_model_data(verbose: bool = True) -> tuple[pd.DataFrame, list[str], dict]:
    """Load features.csv, drop incomplete rows, and return (frame, features, report)."""
    if not cfg.FEATURES_CSV.exists():
        raise SystemExit(
            f"{cfg.FEATURES_CSV} not found — run `python scripts/build_features.py` first.")

    raw = pd.read_csv(cfg.FEATURES_CSV)
    features = feature_columns(raw)

    complete = raw[features].notna().all(axis=1)
    frame = raw[complete].reset_index(drop=True)

    per_column = raw[features].isna().sum()
    per_column = per_column[per_column > 0].sort_values(ascending=False)

    report = {
        "rows_input": int(len(raw)),
        "rows_dropped": int((~complete).sum()),
        "rows_modelled": int(len(frame)),
        "dropped_pct": float((~complete).sum() / len(raw) * 100),
        "n_features": len(features),
        "features": features,
        "nan_by_column": {k: int(v) for k, v in per_column.items()},
        "target_std": float(frame[cfg.TARGET].std()),
        "target_mean": float(frame[cfg.TARGET].mean()),
        "target_min": float(frame[cfg.TARGET].min()),
        "target_max": float(frame[cfg.TARGET].max()),
    }

    if verbose:
        print(f"Loaded {report['rows_input']:,} rows x {report['n_features']} features")
        print(f"  dropped {report['rows_dropped']:,} rows with any NaN feature "
              f"({report['dropped_pct']:.2f}%)")
        print(f"  modelling on {report['rows_modelled']:,} rows")
        if len(per_column):
            print("  NaN sources:")
            for column, count in per_column.items():
                print(f"    {column:<28s} {count:,}")
        print(f"  target: mean {report['target_mean']:.6f}, std {report['target_std']:.6f}, "
              f"range {report['target_min']:.4f}-{report['target_max']:.4f}")

    return frame, features, report


def build_scaler(X: np.ndarray) -> StandardScaler:
    """Fitted standardiser.

    Gradient-boosted trees do not need scaled inputs, but the linear baseline
    does, and later phases may add models that care. Fit it inside each CV fold,
    never on the full dataset — that would leak test-fold statistics into
    training.
    """
    return StandardScaler().fit(X)


def main() -> int:
    frame, features, report = load_model_data()
    keep = [cfg.TARGET, "Latitude", "Longitude"] + features
    cfg.MODEL_DATA_CSV.parent.mkdir(parents=True, exist_ok=True)
    frame[keep].to_csv(cfg.MODEL_DATA_CSV, index=False)
    print(f"\nWrote {cfg.MODEL_DATA_CSV.relative_to(cfg.REPO_ROOT).as_posix()} "
          f"({len(frame):,} rows x {len(keep)} columns)")
    print("  lat/lon retained for splitting and mapping only — not model inputs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
