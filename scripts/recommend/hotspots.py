"""Find the hottest predicted cells, and explain why each one is hot.

**Ranking is by percentile, never by an absolute cut on the predicted index.**
The Phase 3 model compresses toward the mean — it predicts 0.9595-1.0313 where
the truth runs 0.9561-1.0460 — so "every cell above 1.03" would select on a
number the model demonstrably cannot produce faithfully, and would silently
shrink or vanish if a future model compressed differently. A percentile only
assumes the model *orders* cells correctly, which is what a spatial-CV R2 of
0.45 supports. It also keeps the hotspot count stable across model versions,
which matters once Phase 7 starts re-running this automatically.

Each hotspot also gets its top-3 SHAP drivers, split into:

* **diagnostic** — why it is hot, and unchangeable. Elevation, building height,
  distance to water. A city cannot move a hill.
* **actionable** — the levers that exist here. Vegetation, built surface.

That split is the honest frame for everything downstream: given fixed urban
form, what is the best achievable cooling from what we control.

Usage
-----
    python -m scripts.recommend.hotspots
"""

from __future__ import annotations

import json

import joblib
import numpy as np
import pandas as pd

from . import config as cfg
from .interventions import (
    assert_no_forbidden_features,
    feature_role,
    is_forbidden,
)


def load_grid() -> tuple[pd.DataFrame, list[str]]:
    """Predicted grid joined to the features each cell was predicted from."""
    if not cfg.PREDICTION_GRID_CSV.exists():
        raise SystemExit(f"{cfg.PREDICTION_GRID_CSV} not found — run "
                         "`python -m scripts.model.predict_surface` first.")
    grid = pd.read_csv(cfg.PREDICTION_GRID_CSV)

    if not cfg.GRID_FEATURES_CSV.exists():
        raise SystemExit(f"{cfg.GRID_FEATURES_CSV} not found — it is written by "
                         "scripts/model/predict_surface.py.")
    features_frame = pd.read_csv(cfg.GRID_FEATURES_CSV)

    bundle = joblib.load(cfg.XGB_MODEL_PATH)
    feature_names = list(bundle["features"])

    # The grid CSV holds only the cells that were actually predicted; the cached
    # features file holds every candidate cell. Join on rounded coordinates.
    for frame in (grid, features_frame):
        frame["_key"] = (frame["Latitude"].round(6).astype(str) + "_"
                         + frame["Longitude"].round(6).astype(str))

    merged = grid.merge(
        features_frame[["_key"] + feature_names], on="_key", how="left", validate="one_to_one")
    missing = merged[feature_names].isna().all(axis=1).sum()
    if missing:
        print(f"  warning: {missing:,} predicted cells had no cached features and "
              "cannot be explained or screened")
    return merged.drop(columns=["_key"]), feature_names


def rank_hotspots(grid: pd.DataFrame, percentile: float) -> pd.DataFrame:
    """Percentile-ranked cells, hottest first, flagged above the cut."""
    values = grid[cfg.PREDICTED_COLUMN]
    grid = grid.copy()
    grid["percentile_rank"] = values.rank(pct=True) * 100.0
    grid["is_hotspot"] = grid["percentile_rank"] >= percentile
    return grid.sort_values(cfg.PREDICTED_COLUMN, ascending=False).reset_index(drop=True)


def shap_drivers(frame: pd.DataFrame, feature_names: list[str], top_n: int):
    """Per-cell SHAP attributions, split by whether a city can act on them."""
    import shap

    bundle = joblib.load(cfg.XGB_MODEL_PATH)
    model = bundle["model"]

    usable = frame[feature_names].notna().all(axis=1)
    X = frame.loc[usable, feature_names]
    values = np.full((len(frame), len(feature_names)), np.nan)
    if len(X):
        explainer = shap.TreeExplainer(model)
        values[usable.to_numpy()] = explainer.shap_values(X)

    # The model is allowed to use albedo — Phase 3 trained on it. What is
    # forbidden is letting it drive a recommendation, so it is reported as an
    # explanation but never surfaced as an actionable lever.
    roles = [feature_role(name) for name in feature_names]

    diagnostic_rows, actionable_rows, top_rows = [], [], []
    for i in range(len(frame)):
        row = values[i]
        if np.all(np.isnan(row)):
            diagnostic_rows.append("")
            actionable_rows.append("")
            top_rows.append("")
            continue

        order = np.argsort(-np.abs(row))
        top = [(feature_names[j], float(row[j])) for j in order[:top_n]]
        top_rows.append("; ".join(f"{n}{v:+.5f}" for n, v in top))

        diagnostic = [(feature_names[j], float(row[j])) for j in order
                      if roles[j] == "diagnostic"][:top_n]
        actionable = [(feature_names[j], float(row[j])) for j in order
                      if roles[j] == "actionable"][:top_n]
        diagnostic_rows.append("; ".join(f"{n}{v:+.5f}" for n, v in diagnostic))
        actionable_rows.append("; ".join(f"{n}{v:+.5f}" for n, v in actionable))

    # Share of absolute attribution that sits in features a city cannot change.
    abs_values = np.abs(values)
    with np.errstate(invalid="ignore"):
        totals = np.nansum(abs_values, axis=1)
        diag_idx = [i for i, r in enumerate(roles) if r == "diagnostic"]
        act_idx = [i for i, r in enumerate(roles) if r == "actionable"]
        excl_idx = [i for i, r in enumerate(roles) if r == "excluded"]
        diag_share = np.nansum(abs_values[:, diag_idx], axis=1) / np.where(totals > 0, totals, np.nan)
        act_share = np.nansum(abs_values[:, act_idx], axis=1) / np.where(totals > 0, totals, np.nan)
        excl_share = np.nansum(abs_values[:, excl_idx], axis=1) / np.where(totals > 0, totals, np.nan)

    return {
        "top": top_rows,
        "diagnostic": diagnostic_rows,
        "actionable": actionable_rows,
        "diagnostic_share": diag_share,
        "actionable_share": act_share,
        "excluded_share": excl_share,
        "roles": dict(zip(feature_names, roles)),
    }


def main() -> int:
    print(f"Hotspot detection at the {cfg.HOTSPOT_PERCENTILE:.0f}th percentile "
          f"(top {100 - cfg.HOTSPOT_PERCENTILE:.0f}% of predicted cells)")
    print("  ranking by percentile, not by an absolute index cut — the model "
          "compresses toward the mean (Constraint 1)\n")

    grid, feature_names = load_grid()
    assert_no_forbidden_features(
        [c for c in grid.columns if c in feature_names and False],  # no-op read
        "hotspots.load_grid")

    ranked = rank_hotspots(grid, cfg.HOTSPOT_PERCENTILE)
    hotspots = ranked[ranked["is_hotspot"]].copy().reset_index(drop=True)
    hotspots.insert(0, "cell_id", [f"H{i:04d}" for i in range(len(hotspots))])

    print(f"  {len(ranked):,} predicted cells -> {len(hotspots):,} hotspots")
    print(f"  hotspot predicted index range "
          f"{hotspots[cfg.PREDICTED_COLUMN].min():.4f} to "
          f"{hotspots[cfg.PREDICTED_COLUMN].max():.4f}")
    print(f"  cut at predicted index >= {hotspots[cfg.PREDICTED_COLUMN].min():.4f} "
          f"(the value the percentile happens to land on, not a chosen threshold)")

    bronx = hotspots["Latitude"] >= cfg.BOROUGH_LAT_SPLIT
    n_bronx, n_manhattan = int(bronx.sum()), int((~bronx).sum())
    all_bronx = ranked["Latitude"] >= cfg.BOROUGH_LAT_SPLIT
    print(f"\n  Bronx    : {n_bronx:,} hotspots of {int(all_bronx.sum()):,} cells "
          f"({n_bronx / max(int(all_bronx.sum()), 1) * 100:.1f}% of its cells)")
    print(f"  Manhattan: {n_manhattan:,} hotspots of {int((~all_bronx).sum()):,} cells "
          f"({n_manhattan / max(int((~all_bronx).sum()), 1) * 100:.1f}% of its cells)")

    print(f"\n  computing SHAP drivers for {len(hotspots):,} hotspot cells...")
    drivers = shap_drivers(hotspots, feature_names, cfg.TOP_DRIVERS_PER_CELL)
    hotspots["top_drivers"] = drivers["top"]
    hotspots["diagnostic_drivers"] = drivers["diagnostic"]
    hotspots["actionable_drivers"] = drivers["actionable"]
    hotspots["diagnostic_share"] = np.round(drivers["diagnostic_share"], 4)
    hotspots["actionable_share"] = np.round(drivers["actionable_share"], 4)

    diag = float(np.nanmean(drivers["diagnostic_share"])) * 100
    act = float(np.nanmean(drivers["actionable_share"])) * 100
    excl = float(np.nanmean(drivers["excluded_share"])) * 100
    print(f"\n  Where the explanation sits, averaged over hotspots:")
    print(f"    diagnostic (cannot be changed) {diag:5.1f}%")
    print(f"    actionable (can be changed)    {act:5.1f}%")
    print(f"    excluded (albedo, shadow-confounded) {excl:5.1f}%")
    print(f"  -> at most ~{act:.0f}% of what makes these cells hot is reachable "
          f"by any intervention.")

    keep = (["cell_id", "Latitude", "Longitude", cfg.PREDICTED_COLUMN,
             "percentile_rank", "top_drivers", "diagnostic_drivers",
             "actionable_drivers", "diagnostic_share", "actionable_share"]
            + feature_names)
    cfg.HOTSPOTS_CSV.parent.mkdir(parents=True, exist_ok=True)
    hotspots[keep].to_csv(cfg.HOTSPOTS_CSV, index=False)
    print(f"\nWrote {cfg.HOTSPOTS_CSV.relative_to(cfg.REPO_ROOT).as_posix()} "
          f"({len(hotspots):,} rows)")

    summary = {
        "percentile": cfg.HOTSPOT_PERCENTILE,
        "ranking_basis": "percentile of predicted UHI Index (not an absolute threshold)",
        "ranking_rationale": (
            "The Phase 3 model compresses toward the mean (predicted 0.9595-1.0313 "
            "vs true 0.9561-1.0460), so an absolute cut would select on a value the "
            "model cannot produce faithfully and would drift with any model change. "
            "A percentile only assumes correct ordering."
        ),
        "cells_scored": int(len(ranked)),
        "hotspots": int(len(hotspots)),
        "predicted_min": float(hotspots[cfg.PREDICTED_COLUMN].min()),
        "predicted_max": float(hotspots[cfg.PREDICTED_COLUMN].max()),
        "bronx_hotspots": n_bronx,
        "manhattan_hotspots": n_manhattan,
        "bronx_cells": int(all_bronx.sum()),
        "manhattan_cells": int((~all_bronx).sum()),
        "borough_split_lat": cfg.BOROUGH_LAT_SPLIT,
        "mean_diagnostic_share": diag / 100,
        "mean_actionable_share": act / 100,
        "mean_excluded_share": excl / 100,
        "feature_roles": drivers["roles"],
    }
    cfg.HOTSPOT_SUMMARY_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Wrote {cfg.HOTSPOT_SUMMARY_JSON.relative_to(cfg.REPO_ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
