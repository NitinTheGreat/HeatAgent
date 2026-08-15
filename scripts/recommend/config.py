"""Phase 5 configuration — every tunable in one place."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

PROCESSED = REPO_ROOT / "data" / "processed"
PREDICTION_GRID_CSV = PROCESSED / "prediction_grid.csv"
GRID_FEATURES_CSV = PROCESSED / "cache" / "prediction_grid_features.csv"
HOTSPOTS_CSV = PROCESSED / "hotspots.csv"
RECOMMENDATIONS_CSV = PROCESSED / "recommendations.csv"

MODELS_DIR = REPO_ROOT / "models"
XGB_MODEL_PATH = MODELS_DIR / "xgb_baseline.joblib"

DOCS_DIR = REPO_ROOT / "docs"
FEATURE_IMPORTANCE_JSON = DOCS_DIR / "feature_importance.json"
COST_BENEFIT_PNG = DOCS_DIR / "cost_benefit_curve.png"
HOTSPOT_SUMMARY_JSON = DOCS_DIR / "hotspot_summary.json"
OPTIMISER_RESULTS_JSON = DOCS_DIR / "optimiser_results.json"

WEB_LAYERS_DIR = REPO_ROOT / "web" / "layers"

PREDICTED_COLUMN = "predicted_uhi_index"

# --------------------------------------------------------------------------
# Hotspot detection
# --------------------------------------------------------------------------
# Constraint 1: the model compresses toward the mean (predicted 0.9595-1.0313
# against a true 0.9561-1.0460), so an absolute cut on the predicted index would
# be reading a number the model cannot produce faithfully. Rank by percentile
# instead — that only assumes the model orders cells correctly, which is what a
# spatial-CV R2 of 0.45 supports, rather than assuming it is calibrated.
HOTSPOT_PERCENTILE = 90.0     # top 10% of predicted cells
TOP_DRIVERS_PER_CELL = 3

# The Harlem River separates Manhattan from the Bronx across this AOI. Roughly
# 40.80 N east of the Hudson; good enough to split the two boroughs for
# reporting, and stated as an approximation rather than a boundary polygon.
BOROUGH_LAT_SPLIT = 40.800

# --------------------------------------------------------------------------
# Optimiser
# --------------------------------------------------------------------------
BUDGET_SWEEP_USD = [1_000_000, 5_000_000, 10_000_000, 25_000_000]
DEFAULT_BUDGET_USD = 10_000_000

# Deployment is quantised so the knapsack stays tractable: an intervention is
# taken in whole steps of this share of a cell's physical capacity.
CAPACITY_STEPS = 4

# --------------------------------------------------------------------------
# Provisional cooling coefficients — PHASE 6 REPLACES THESE
# --------------------------------------------------------------------------
# These exist ONLY so the optimiser can be built and tested end to end. They are
# order-of-magnitude placeholders, not literature values, and every number this
# phase reports that derives from them is labelled provisional.
#
# Phase 6 replaces `optimize.default_cooling_estimate` with a literature-derived
# function of the same signature. Nothing else in the optimiser changes.
PROVISIONAL_COOLING_PER_UNIT = {
    "street_trees":   0.00012,   # per tree
    "cool_roof":      0.00060,   # per 1,000 m2 of roof
    "green_roof":     0.00150,   # per 1,000 m2 of roof
    "cool_pavement":  0.00045,   # per 1,000 m2 of pavement
    "pocket_park":    0.00320,   # per 1,000 m2 converted
}
COOLING_UNITS = "UHI Index points (provisional, Phase 6 supplies real values)"
