"""Predict the UHI Index across the whole study area, not just where someone drove.

This is what the satellite features were for. The traverse covers a few hundred
kilometres of street; the features exist everywhere, so the model can be asked
about every block in between.

How it works: lay a 100 m grid over the AOI, run the *same* Phase 2 feature
modules on the grid centroids, and predict. Reusing the modules rather than
reimplementing them is deliberate — a grid built by different code would drift
from the training features and the predictions would quietly mean something
else.

Where the surface stops, and why:

* **Outside the traverse envelope.** The grid is clipped to the convex hull of
  the training points buffered by 500 m. Beyond that the model is extrapolating
  into land it has no evidence about — New Jersey sits inside the AOI bounding
  box and no reading was ever taken there.
* **Over water.** Cells whose 100 m NDWI mean is positive are dropped. The model
  was trained on street-level readings; it has nothing sensible to say about the
  middle of the Hudson.
* **Under cloud.** Cells with any missing feature are dropped, the same rule the
  training data got.

Usage
-----
    python -m scripts.model.predict_surface
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pyproj
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from features import albedo, buildings, extra_features, landsat_lst  # noqa: E402
from features import osm_proximity, sentinel2_indices  # noqa: E402
from features import config as fcfg  # noqa: E402
from features.common import CACHE, robust_range, update_bounds_json, write_png_overlay  # noqa: E402

from . import config as cfg  # noqa: E402

FEATURE_MODULES = [
    ("sentinel2_indices", sentinel2_indices),
    ("landsat_lst", landsat_lst),
    ("albedo", albedo),
    ("buildings", buildings),
    ("osm_proximity", osm_proximity),
    ("extra_features", extra_features),
]

HULL_BUFFER_M = 500.0
GRID_CACHE = fcfg.CACHE_DIR / "prediction_grid_features.csv"


def build_grid(training: pd.DataFrame, spacing_m: float) -> pd.DataFrame:
    """Regular grid over the AOI, clipped to the buffered traverse envelope."""
    import geopandas as gpd
    from shapely.geometry import MultiPoint

    to_metric = pyproj.Transformer.from_crs(cfg.WGS84, cfg.METRIC_CRS, always_xy=True)
    to_wgs = pyproj.Transformer.from_crs(cfg.METRIC_CRS, cfg.WGS84, always_xy=True)

    tx, ty = to_metric.transform(training["Longitude"].to_numpy(),
                                 training["Latitude"].to_numpy())
    envelope = MultiPoint(list(zip(tx, ty))).convex_hull.buffer(HULL_BUFFER_M)

    xs = np.arange(tx.min() - HULL_BUFFER_M, tx.max() + HULL_BUFFER_M + spacing_m, spacing_m)
    ys = np.arange(ty.min() - HULL_BUFFER_M, ty.max() + HULL_BUFFER_M + spacing_m, spacing_m)
    mesh_x, mesh_y = np.meshgrid(xs, ys)

    cells = gpd.GeoDataFrame(
        {"row": np.repeat(np.arange(len(ys)), len(xs)),
         "col": np.tile(np.arange(len(xs)), len(ys))},
        geometry=gpd.points_from_xy(mesh_x.ravel(), mesh_y.ravel()),
        crs=cfg.METRIC_CRS,
    )
    inside = cells[cells.geometry.within(envelope)].reset_index(drop=True)

    lon, lat = to_wgs.transform(inside.geometry.x.to_numpy(), inside.geometry.y.to_numpy())
    grid = pd.DataFrame({
        "row": inside["row"].to_numpy(),
        "col": inside["col"].to_numpy(),
        "Longitude": lon,
        "Latitude": lat,
    })
    grid.attrs["shape"] = (len(ys), len(xs))
    grid.attrs["x_origin"] = float(xs[0])
    grid.attrs["y_origin"] = float(ys[0])
    grid.attrs["spacing"] = float(spacing_m)
    return grid


def compute_grid_features(grid: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    """Run every Phase 2 feature module on the grid centroids, cached to disk."""
    if GRID_CACHE.exists():
        cached = pd.read_csv(GRID_CACHE)
        if len(cached) == len(grid) and set(features).issubset(cached.columns):
            CACHE.hit("prediction grid features")
            print(f"  reusing cached grid features ({len(cached):,} cells)")
            return cached
        print("  cached grid features do not match the current grid — recomputing")

    CACHE.miss("prediction grid features")
    frame = grid.copy()
    for name, module in FEATURE_MODULES:
        started = time.time()
        print(f"  [{name}]", end=" ", flush=True)
        try:
            produced, _ = module.extract(grid)
            for column in produced.columns:
                frame[column] = produced[column].to_numpy()
            print(f"{len(produced.columns)} columns in {time.time() - started:.1f}s")
        except Exception as exc:
            print(f"FAILED {type(exc).__name__}: {exc}")

    GRID_CACHE.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(GRID_CACHE, index=False)
    return frame


def main() -> int:
    started = time.time()

    if not cfg.XGB_MODEL_PATH.exists():
        raise SystemExit(f"{cfg.XGB_MODEL_PATH} not found — run "
                         "`python -m scripts.model.train_baseline` first.")

    bundle = joblib.load(cfg.XGB_MODEL_PATH)
    model, features = bundle["model"], bundle["features"]

    training = pd.read_csv(cfg.MODEL_DATA_CSV)
    grid = build_grid(training, cfg.GRID_SPACING_M)
    shape = grid.attrs["shape"]
    print(f"Grid: {cfg.GRID_SPACING_M:.0f} m spacing, {shape[0]} x {shape[1]} cells, "
          f"{len(grid):,} inside the traverse envelope "
          f"(convex hull + {HULL_BUFFER_M:.0f} m)")

    frame = compute_grid_features(grid, features)
    for column in grid.columns:
        if column not in frame.columns:
            frame[column] = grid[column].to_numpy()

    missing = [c for c in features if c not in frame.columns]
    if missing:
        raise SystemExit(f"grid features missing: {missing}")

    # --- masks ---------------------------------------------------------------
    complete = frame[features].notna().all(axis=1)
    water = frame["ndwi_mean_100m"] > 0 if "ndwi_mean_100m" in frame else pd.Series(False, index=frame.index)
    usable = complete & ~water

    print(f"  {int(complete.sum()):,} cells with complete features "
          f"({int((~complete).sum()):,} dropped: cloud or no coverage)")
    print(f"  {int(water.sum()):,} further cells dropped as open water")
    print(f"  predicting {int(usable.sum()):,} cells")

    predictions = np.full(len(frame), np.nan)
    predictions[usable.to_numpy()] = model.predict(
        frame.loc[usable, features].to_numpy(dtype="float64"))
    frame["predicted_uhi_index"] = predictions

    out = frame.loc[usable, ["Latitude", "Longitude", "predicted_uhi_index"]].copy()
    out["predicted_uhi_index"] = out["predicted_uhi_index"].round(5)
    out["Latitude"] = out["Latitude"].round(6)
    out["Longitude"] = out["Longitude"].round(6)
    cfg.PREDICTION_GRID_CSV.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(cfg.PREDICTION_GRID_CSV, index=False)
    print(f"\nWrote {cfg.PREDICTION_GRID_CSV.relative_to(cfg.REPO_ROOT).as_posix()} "
          f"({len(out):,} cells)")
    print(f"  predicted range {out['predicted_uhi_index'].min():.4f} to "
          f"{out['predicted_uhi_index'].max():.4f} "
          f"(training target range {training[cfg.TARGET].min():.4f} to "
          f"{training[cfg.TARGET].max():.4f})")

    # --- raster overlay ------------------------------------------------------
    height, width = shape
    canvas = np.full((height, width), np.nan)
    canvas[frame["row"].to_numpy(), frame["col"].to_numpy()] = predictions

    spacing = grid.attrs["spacing"]
    raster = xr.DataArray(
        canvas[::-1],   # grid rows run south-to-north; rasters run north-to-south
        dims=("y", "x"),
        coords={
            "y": (grid.attrs["y_origin"] + (np.arange(height) + 0.5) * spacing)[::-1],
            "x": grid.attrs["x_origin"] + (np.arange(width) + 0.5) * spacing,
        },
    ).rio.write_crs(cfg.METRIC_CRS).rio.write_nodata(np.nan)

    lo, hi = robust_range(raster, 2, 98)
    bounds = write_png_overlay(
        raster, cfg.PREDICTION_SURFACE_PNG, "RdYlBu", lo, hi, reverse=True)
    bounds["grid_spacing_m"] = cfg.GRID_SPACING_M
    bounds["cells"] = int(usable.sum())
    update_bounds_json("prediction", bounds)
    print(f"Wrote {cfg.PREDICTION_SURFACE_PNG.relative_to(cfg.REPO_ROOT).as_posix()} "
          f"(colour range {lo:.4f}-{hi:.4f})")

    print(f"\nRuntime {time.time() - started:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
