"""SHAP attribution for the fitted XGBoost baseline.

Produces:

    docs/shap_summary.png        beeswarm — direction and spread per feature
    docs/shap_importance.png     mean |SHAP| bar chart
    docs/feature_importance.json ranked importances, for Phase 5 to consume

The JSON is the part later phases depend on. Phase 5 has to answer "which lever
matters at *this* hotspot", so it needs per-feature importance in a machine-
readable form rather than a picture, along with the sign of each feature's
average effect and whether the feature is something an intervention can move.

A caveat that belongs on every reading of these plots: SHAP explains **the
model**, not the city. If two features are correlated the model may lean on
either, and attribution follows the model's choice, not physical causation.

Usage
-----
    python -m scripts.model.explain
"""

from __future__ import annotations

import json

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

from . import config as cfg
from .prepare_data import load_model_data

# Features an intervention can actually change, versus ones that merely
# describe the site. Phase 5 needs this distinction: telling a city to move a
# neighbourhood further from a river is not a recommendation.
ACTIONABLE = {
    "ndvi_point", "ndvi_mean_100m", "ndvi_std_100m",          # plant trees
    "albedo_point", "albedo_mean_100m", "albedo_std_100m",    # repaint roofs (see caveat)
    "ndbi_point", "ndbi_mean_100m", "ndbi_std_100m",          # de-pave, green roofs
    "building_area_frac_200m",                                 # built form, slow to change
}

# Columns the Phase 2 investigation showed are confounded by building shadow.
SHADOW_CONFOUNDED = {"albedo_point", "albedo_mean_100m", "albedo_std_100m"}


def main() -> int:
    if not cfg.XGB_MODEL_PATH.exists():
        raise SystemExit(
            f"{cfg.XGB_MODEL_PATH} not found — run "
            "`python -m scripts.model.train_baseline` first.")

    bundle = joblib.load(cfg.XGB_MODEL_PATH)
    model, features = bundle["model"], bundle["features"]

    frame, loaded_features, _ = load_model_data(verbose=False)
    if loaded_features != features:
        print("WARNING: features.csv columns differ from those the model was trained on; "
              "using the model's column order.")
    X = frame[features]

    print(f"Computing SHAP values for {len(X):,} rows x {len(features)} features...")
    explainer = shap.TreeExplainer(model)
    shap_values = explainer.shap_values(X)

    mean_abs = np.abs(shap_values).mean(axis=0)
    # Sign of the average effect: does a high value of this feature push the
    # prediction up or down? Correlate the feature with its own SHAP value.
    signs = []
    for i, name in enumerate(features):
        column = X[name].to_numpy()
        if np.std(column) < 1e-12:
            signs.append(0.0)
        else:
            signs.append(float(np.corrcoef(column, shap_values[:, i])[0, 1]))

    ranking = (
        pd.DataFrame({"feature": features, "mean_abs_shap": mean_abs, "direction": signs})
        .sort_values("mean_abs_shap", ascending=False)
        .reset_index(drop=True)
    )

    print(f"\nTop 12 drivers by mean |SHAP|")
    print("-" * 72)
    print(f"{'#':>2s}  {'feature':<30s} {'mean|SHAP|':>11s}  {'effect':<24s}")
    for i, row in ranking.head(12).iterrows():
        effect = ("higher value -> hotter" if row["direction"] > 0.1 else
                  "higher value -> cooler" if row["direction"] < -0.1 else
                  "mixed / non-monotonic")
        note = "  [shadow-confounded]" if row["feature"] in SHADOW_CONFOUNDED else ""
        print(f"{i + 1:2d}. {row['feature']:<30s} {row['mean_abs_shap']:11.6f}  "
              f"{effect:<24s}{note}")

    # --- how the shadow-confounded albedo columns behaved -------------------
    albedo_rows = ranking[ranking["feature"].isin(SHADOW_CONFOUNDED)]
    print("\nAlbedo columns (Phase 2 found these encode building shadow, not reflectivity):")
    for _, row in albedo_rows.iterrows():
        rank = int(ranking.index[ranking["feature"] == row["feature"]][0]) + 1
        print(f"  {row['feature']:<24s} rank {rank:>2d}/{len(features)}  "
              f"mean|SHAP| {row['mean_abs_shap']:.6f}  direction {row['direction']:+.3f}")

    # --- plots --------------------------------------------------------------
    cfg.DOCS_DIR.mkdir(parents=True, exist_ok=True)

    plt.figure()
    shap.summary_plot(shap_values, X, show=False, max_display=18, plot_size=(10, 8))
    plt.title("SHAP: how each feature moves the predicted UHI Index",
              fontsize=12, loc="left", pad=14)
    plt.tight_layout()
    plt.savefig(cfg.DOCS_DIR / "shap_summary.png", dpi=140,
                bbox_inches="tight", facecolor="white")
    plt.close()

    top = ranking.head(18).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 7), dpi=140)
    colours = ["#d1372a" if d > 0.1 else "#2166ac" if d < -0.1 else "#8b929e"
               for d in top["direction"]]
    ax.barh(top["feature"], top["mean_abs_shap"], color=colours, height=0.72)
    ax.set_xlabel("mean |SHAP| — average effect on the predicted UHI Index", fontsize=10)
    ax.set_title("Feature importance (XGBoost, spatial-CV baseline)\n"
                 "red = higher value predicts hotter, blue = predicts cooler",
                 fontsize=12, loc="left", pad=12)
    ax.grid(axis="x", color="#e9ebee", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors="#4a5058", labelsize=9, length=0)
    fig.tight_layout()
    fig.savefig(cfg.DOCS_DIR / "shap_importance.png",
                bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # --- machine-readable output for Phase 5 --------------------------------
    total = float(ranking["mean_abs_shap"].sum())
    payload = {
        "model": "xgboost_baseline",
        "model_path": cfg.XGB_MODEL_PATH.relative_to(cfg.REPO_ROOT).as_posix(),
        "n_rows_explained": int(len(X)),
        "base_value": float(explainer.expected_value),
        "caveat": (
            "SHAP explains the model, not the city. Correlated features share credit "
            "according to what the model leaned on, which is not the same as physical "
            "causation. The albedo columns are additionally confounded by building "
            "shadow (Phase 2 finding) and must not be read as surface reflectivity."
        ),
        "features": [
            {
                "feature": row["feature"],
                "mean_abs_shap": float(row["mean_abs_shap"]),
                "share": float(row["mean_abs_shap"] / total) if total else 0.0,
                "rank": i + 1,
                "direction": float(row["direction"]),
                "effect": ("hotter" if row["direction"] > 0.1
                           else "cooler" if row["direction"] < -0.1 else "mixed"),
                "actionable": row["feature"] in ACTIONABLE,
                "shadow_confounded": row["feature"] in SHADOW_CONFOUNDED,
            }
            for i, row in ranking.iterrows()
        ],
    }
    cfg.IMPORTANCE_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print(f"\nWrote docs/shap_summary.png, docs/shap_importance.png, "
          f"docs/feature_importance.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
