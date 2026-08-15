"""Broadband surface albedo from Sentinel-2, Liang (2001).

    albedo = 0.356*B02 + 0.130*B04 + 0.373*B08 + 0.085*B11 + 0.072*B12 - 0.0018

Bands are surface reflectance, i.e. raw L2A digital numbers divided by 10000.
Albedo is the fraction of incoming sunlight a surface reflects: a white roof
near 0.6 stays cool, fresh asphalt near 0.1 absorbs almost everything and
re-radiates it as heat, so the expected correlation with UHI Index is negative.

This module deliberately reuses the scene `sentinel2_indices` already chose, so
albedo and the spectral indices always describe the same overpass.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import xarray as xr

from . import config as cfg
from . import sentinel2_indices as s2
from .common import (
    ModuleResult,
    cached_raster,
    robust_range,
    sample_with_buffer,
    update_bounds_json,
    write_png_overlay,
)

# Liang (2001), "Narrowband to broadband conversions of land surface albedo I",
# Remote Sensing of Environment 76(2), the coefficient set for this band group.
LIANG_COEFFICIENTS = {"B02": 0.356, "B04": 0.130, "B08": 0.373, "B11": 0.085, "B12": 0.072}
LIANG_CONSTANT = -0.0018


def build_albedo_raster(item_id: str, mask: xr.DataArray | None) -> xr.DataArray:
    """Cached albedo raster on the shared 10 m grid."""
    def build() -> xr.DataArray:
        reference = s2.load_band(item_id, "B04")
        total = None
        for band, weight in LIANG_COEFFICIENTS.items():
            contribution = s2.load_band(item_id, band, like=reference) * weight
            total = contribution if total is None else total + contribution
        albedo = total + LIANG_CONSTANT
        # Physically albedo is a fraction; anything outside [0, 1] is a bad pixel.
        # DataArray.where keeps the spatial_ref coord that xr.where would drop.
        albedo = albedo.where((albedo >= 0) & (albedo <= 1))
        if mask is not None:
            albedo = albedo.where(~mask)
        return (albedo.rio.write_crs(reference.rio.crs)
                      .rio.write_transform(reference.rio.transform())
                      .rio.write_nodata(np.nan))

    return cached_raster(f"s2_{item_id}_albedo", build)


def extract(points: pd.DataFrame) -> tuple[pd.DataFrame, ModuleResult]:
    result = ModuleResult(name="albedo")
    out = pd.DataFrame(index=points.index)
    radius = cfg.BUFFER_RADIUS_M
    columns = [f"albedo_point", f"albedo_mean_{radius}m", f"albedo_std_{radius}m"]

    try:
        decision = s2.select_scene(result)
        item_id = decision["chosen"]["id"]
    except Exception as exc:
        result.fail(f"scene selection failed: {type(exc).__name__}: {exc}")
        for column in columns:
            out[column] = np.nan
        result.columns = columns
        return out, result

    print(f"  reusing Sentinel-2 scene {item_id}")

    try:
        mask = s2.cloud_mask(item_id, s2.load_band(item_id, "B04"))
    except Exception as exc:
        result.fail(f"cloud mask unavailable, albedo left unmasked: {type(exc).__name__}: {exc}")
        mask = None

    try:
        raster = build_albedo_raster(item_id, mask)
        point, mean, std = sample_with_buffer(
            raster, points["Longitude"].to_numpy(), points["Latitude"].to_numpy(), radius)
    except Exception as exc:
        result.fail(f"albedo extraction failed: {type(exc).__name__}: {exc}")
        for column in columns:
            out[column] = np.nan
        result.columns = columns
        return out, result

    out[columns[0]] = point
    out[columns[1]] = mean
    out[columns[2]] = std
    print(f"    albedo: {int(np.isnan(point).sum()):,} points NaN, "
          f"median {np.nanmedian(point):.3f}")

    try:
        lo, hi = robust_range(raster)
        bounds = write_png_overlay(
            raster, cfg.WEB_LAYERS_DIR / "albedo.png", "cividis", lo, hi)
        update_bounds_json("albedo", bounds)
    except Exception as exc:
        result.fail(f"albedo PNG export failed: {type(exc).__name__}: {exc}")

    result.columns = columns
    result.provenance["albedo_formula"] = (
        "Liang (2001): " +
        " + ".join(f"{w}*{b}" for b, w in LIANG_COEFFICIENTS.items()) +
        f" {LIANG_CONSTANT}"
    )
    result.provenance["albedo_scene"] = item_id
    return out, result
