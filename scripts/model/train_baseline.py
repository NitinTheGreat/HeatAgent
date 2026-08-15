"""Baseline models for the UHI Index, evaluated under spatial cross-validation.

Four models, all scored the same way:

    mean       predict the global mean — the floor any model must beat
    linear     standardised linear regression
    rf         random forest
    xgboost    gradient-boosted trees — the headline

Each is run under both protocols: a random 5-fold split and a spatially blocked
5-fold split. The random numbers are reported not because they are meaningful but
because the gap between the two is what quantifies how much a random split
flatters a dense traverse.

**Reading the errors.** The UHI Index has a standard deviation of about 0.016
across a total range of 0.09. An RMSE of 0.012 sounds tiny and is not: it is
three quarters of the spread the model is supposed to explain. Every metric here
is therefore also reported as a percentage of the target standard deviation, and
R2 is the number to read first.

**Tuning.** The XGBoost search runs inside spatially blocked folds on the
training portion only; the holdout blocks are never seen during the search. CV
scores for the tuned model carry the mild optimism of having chosen parameters
on those same folds — the untouched spatial holdout at the end is the clean
number.

Usage
-----
    python -m scripts.model.train_baseline
"""

from __future__ import annotations

import json
import time

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import RandomizedSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

from . import config as cfg
from . import spatial_cv
from .prepare_data import load_model_data


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------
def metrics(y_true: np.ndarray, y_pred: np.ndarray, target_std: float) -> dict:
    residual = y_pred - y_true
    rmse = float(np.sqrt(np.mean(residual ** 2)))
    mae = float(np.mean(np.abs(residual)))
    ss_res = float(np.sum(residual ** 2))
    ss_tot = float(np.sum((y_true - y_true.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    return {
        "rmse": rmse,
        "mae": mae,
        "r2": float(r2),
        "rmse_pct_of_std": float(rmse / target_std * 100),
        "mae_pct_of_std": float(mae / target_std * 100),
        "n": int(len(y_true)),
    }


class MeanPredictor:
    """Predict the training mean. The bar every other model has to clear."""

    def fit(self, X, y):
        self.value_ = float(np.mean(y))
        return self

    def predict(self, X):
        return np.full(len(X), self.value_)


def make_model(name: str, params: dict | None = None):
    if name == "mean":
        return MeanPredictor()
    if name == "linear":
        # Scaler fitted inside each fold via the pipeline, so test-fold
        # statistics never reach the training data.
        return make_pipeline(StandardScaler(), LinearRegression())
    if name == "rf":
        return RandomForestRegressor(
            n_estimators=400, min_samples_leaf=2, n_jobs=-1,
            random_state=cfg.RANDOM_SEED)
    if name == "xgboost":
        return XGBRegressor(**{**cfg.XGB_BASE_PARAMS, **(params or {})})
    raise ValueError(f"unknown model {name}")


# ---------------------------------------------------------------------------
# Cross-validation
# ---------------------------------------------------------------------------
def cross_validate(name: str, X, y, folds, target_std: float, params=None):
    """Pooled out-of-fold metrics, plus the per-fold spread."""
    oof = np.full(len(y), np.nan)
    per_fold = []
    for train_idx, test_idx in folds:
        model = make_model(name, params)
        model.fit(X[train_idx], y[train_idx])
        pred = model.predict(X[test_idx])
        oof[test_idx] = pred
        per_fold.append(metrics(y[test_idx], pred, target_std))

    pooled = metrics(y, oof, target_std)
    # Per-fold scores are kept in full, not just summarised. With five folds the
    # spread across them is the only thing that says whether a gap between two
    # models is real, and Phase 4 compares against these numbers directly.
    for key in ("rmse", "mae", "r2"):
        pooled[f"{key}_mean"] = float(np.mean([f[key] for f in per_fold]))
        pooled[f"{key}_std"] = float(np.std([f[key] for f in per_fold]))
    pooled["per_fold_r2"] = [round(f["r2"], 4) for f in per_fold]
    pooled["per_fold_rmse"] = [round(f["rmse"], 6) for f in per_fold]
    pooled["fold_rmse_std"] = pooled["rmse_std"]
    pooled["fold_r2_min"] = float(np.min([f["r2"] for f in per_fold]))
    pooled["fold_r2_max"] = float(np.max([f["r2"] for f in per_fold]))
    return pooled, oof


def tune_xgboost(X, y, blocks, target_std: float) -> dict:
    """Randomised search inside spatially blocked folds on the training data."""
    print("\nTuning XGBoost inside spatially blocked folds "
          f"({cfg.XGB_SEARCH_ITERATIONS} candidates x {cfg.N_FOLDS} folds)...")
    search = RandomizedSearchCV(
        estimator=XGBRegressor(**cfg.XGB_BASE_PARAMS),
        param_distributions=cfg.XGB_SEARCH_SPACE,
        n_iter=cfg.XGB_SEARCH_ITERATIONS,
        scoring="neg_root_mean_squared_error",
        cv=spatial_cv.spatial_folds(blocks, cfg.N_FOLDS),
        random_state=cfg.RANDOM_SEED,
        n_jobs=1,          # XGBoost already uses every core
        refit=False,
        verbose=0,
    )
    search.fit(X, y, groups=blocks)
    best = dict(search.best_params_)
    print(f"  best spatial-CV RMSE {-search.best_score_:.6f} "
          f"({-search.best_score_ / target_std * 100:.1f}% of target std)")
    print(f"  params: {best}")
    return best


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    started = time.time()
    frame, features, prep = load_model_data()
    target_std = prep["target_std"]

    X = frame[features].to_numpy(dtype="float64")
    y = frame[cfg.TARGET].to_numpy(dtype="float64")
    blocks = spatial_cv.assign_blocks(
        frame["Latitude"].to_numpy(), frame["Longitude"].to_numpy())

    block_info = spatial_cv.describe(frame)
    print(f"\nSpatial blocking: {block_info['n_blocks']} blocks of "
          f"{cfg.SPATIAL_BLOCK_SIZE_M:.0f} m, median "
          f"{block_info['points_per_block_median']:.0f} points each")
    if "median_nearest_train_m_random" in block_info:
        print(f"  median distance from a test point to its nearest training point:")
        print(f"    random folds  {block_info['median_nearest_train_m_random']:7.1f} m "
              f"<- near-duplicate neighbours leak straight across the split")
        print(f"    spatial folds {block_info['median_nearest_train_m_spatial']:7.1f} m")

    # --- final holdout, reserved before any fitting or tuning ---------------
    train_idx, holdout_idx = spatial_cv.spatial_holdout(blocks)
    print(f"\nSpatial holdout: {len(holdout_idx):,} points in whole blocks "
          f"({len(holdout_idx) / len(frame) * 100:.1f}%), never seen until the last step")

    X_train, y_train, blocks_train = X[train_idx], y[train_idx], blocks[train_idx]
    X_hold, y_hold = X[holdout_idx], y[holdout_idx]

    best_params = tune_xgboost(X_train, y_train, blocks_train, target_std)

    # --- both protocols, all four models ------------------------------------
    random_fold_list = spatial_cv.random_folds(len(y))
    spatial_fold_list = spatial_cv.spatial_folds(blocks)

    results: dict[str, dict] = {}
    oof_spatial: dict[str, np.ndarray] = {}

    print(f"\n{'model':<10s} {'protocol':<9s} {'RMSE':>9s} {'%std':>7s} "
          f"{'MAE':>9s} {'R2':>8s}")
    print("-" * 58)
    for name in ("mean", "linear", "rf", "xgboost"):
        params = best_params if name == "xgboost" else None
        results[name] = {}
        for protocol, folds in (("random", random_fold_list), ("spatial", spatial_fold_list)):
            scores, oof = cross_validate(name, X, y, folds, target_std, params)
            results[name][protocol] = scores
            if protocol == "spatial":
                oof_spatial[name] = oof
            print(f"{name:<10s} {protocol:<9s} {scores['rmse']:9.6f} "
                  f"{scores['rmse_pct_of_std']:6.1f}% {scores['mae']:9.6f} "
                  f"{scores['r2']:8.4f}")

    # --- fit the final model and score it once on the holdout ---------------
    final = make_model("xgboost", best_params)
    final.fit(X_train, y_train)
    holdout_scores = metrics(y_hold, final.predict(X_hold), target_std)
    results["xgboost"]["spatial_holdout"] = holdout_scores
    print(f"\nFinal XGBoost on the untouched spatial holdout:")
    print(f"  RMSE {holdout_scores['rmse']:.6f} "
          f"({holdout_scores['rmse_pct_of_std']:.1f}% of target std)   "
          f"MAE {holdout_scores['mae']:.6f}   R2 {holdout_scores['r2']:.4f}")

    cfg.MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {"model": final, "features": features, "params": best_params,
         "target": cfg.TARGET, "trained_on_rows": int(len(train_idx))},
        cfg.XGB_MODEL_PATH,
    )
    print(f"\nSaved {cfg.XGB_MODEL_PATH.relative_to(cfg.REPO_ROOT).as_posix()}")

    # --- per-point out-of-fold predictions, for the dashboard error map -----
    predictions = frame[["Latitude", "Longitude", cfg.TARGET]].copy()
    predictions["predicted"] = oof_spatial["xgboost"]
    predictions["error"] = predictions["predicted"] - predictions[cfg.TARGET]
    predictions["block"] = blocks
    predictions["in_holdout"] = False
    predictions.loc[holdout_idx, "in_holdout"] = True
    predictions.to_csv(cfg.POINT_PREDICTIONS_CSV, index=False)
    print(f"Saved {cfg.POINT_PREDICTIONS_CSV.relative_to(cfg.REPO_ROOT).as_posix()} "
          f"(out-of-fold spatial predictions for every modelled point)")

    gap = results["xgboost"]["random"]["r2"] - results["xgboost"]["spatial"]["r2"]
    payload = {
        "generated": time.strftime("%Y-%m-%d %H:%M"),
        "runtime_s": round(time.time() - started, 1),
        "data": prep,
        "blocking": block_info,
        "holdout_points": int(len(holdout_idx)),
        "xgb_params": best_params,
        "results": results,
        "random_minus_spatial_r2": float(gap),
    }
    cfg.RESULTS_JSON.parent.mkdir(parents=True, exist_ok=True)
    cfg.RESULTS_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved {cfg.RESULTS_JSON.relative_to(cfg.REPO_ROOT).as_posix()}")

    print(f"\nRandom CV R2 exceeds spatial CV R2 by {gap:.4f} - that gap is the "
          f"optimism a random split would have bought.")
    print(f"Runtime {time.time() - started:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
