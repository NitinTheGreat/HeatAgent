"""Phase 3 modelling package.

    config.py           every tunable parameter
    prepare_data.py     features.csv -> modelling table (drops NaN rows)
    spatial_cv.py       spatial blocking, folds, and the holdout split
    train_baseline.py   mean / linear / random forest / XGBoost under both protocols
    explain.py          SHAP attribution for the fitted XGBoost model
    predict_surface.py  full-AOI prediction grid and raster overlay
"""
