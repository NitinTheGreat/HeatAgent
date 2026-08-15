"""Phase 3 modelling configuration — every tunable in one place."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

FEATURES_CSV = REPO_ROOT / "data" / "processed" / "features.csv"
MODEL_DATA_CSV = REPO_ROOT / "data" / "processed" / "model_data.csv"
PREDICTION_GRID_CSV = REPO_ROOT / "data" / "processed" / "prediction_grid.csv"
POINT_PREDICTIONS_CSV = REPO_ROOT / "data" / "processed" / "point_predictions.csv"

MODELS_DIR = REPO_ROOT / "models"
XGB_MODEL_PATH = MODELS_DIR / "xgb_baseline.joblib"

DOCS_DIR = REPO_ROOT / "docs"
WEB_LAYERS_DIR = REPO_ROOT / "web" / "layers"
RESULTS_JSON = DOCS_DIR / "model_results.json"
IMPORTANCE_JSON = DOCS_DIR / "feature_importance.json"

TARGET = "UHI Index"

# Never model inputs. Latitude and Longitude would let a tree memorise "the
# Bronx is hot" instead of learning why, which collapses the moment the model
# is pointed at another city — and the EY challenge rules prohibit them outright.
EXCLUDED_FROM_FEATURES = ["datetime", "Latitude", "Longitude", TARGET]

# --------------------------------------------------------------------------
# Spatial cross-validation
# --------------------------------------------------------------------------
# Side length of the square blocks the AOI is cut into. Every point in a block
# lands in the same fold, so a fold's test points are never within one block of
# its training points. 500 m comfortably exceeds the spacing of the traverse.
SPATIAL_BLOCK_SIZE_M = 500.0

N_FOLDS = 5
HOLDOUT_FRACTION = 0.20   # share of blocks reserved as a final untouched test set
RANDOM_SEED = 42

METRIC_CRS = "EPSG:32618"  # UTM 18N — block edges in true metres
WGS84 = "EPSG:4326"

# --------------------------------------------------------------------------
# Prediction surface
# --------------------------------------------------------------------------
GRID_SPACING_M = 100.0
PREDICTION_SURFACE_PNG = WEB_LAYERS_DIR / "prediction_surface.png"

# --------------------------------------------------------------------------
# XGBoost search space — deliberately small. A wide search tuned inside CV on
# 8k rows would just fit the folds.
# --------------------------------------------------------------------------
XGB_BASE_PARAMS = {
    "objective": "reg:squarederror",
    "tree_method": "hist",
    "random_state": RANDOM_SEED,
    "n_jobs": -1,
}

XGB_SEARCH_SPACE = {
    "n_estimators": [300, 600, 900],
    "max_depth": [3, 4, 6],
    "learning_rate": [0.03, 0.06, 0.1],
    "subsample": [0.7, 0.9],
    "colsample_bytree": [0.7, 0.9],
    "min_child_weight": [1, 5, 10],
    "reg_lambda": [1.0, 5.0],
}
XGB_SEARCH_ITERATIONS = 25
