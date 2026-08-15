"""NDVI, NDBI and NDWI from Sentinel-2 L2A (Microsoft Planetary Computer).

    NDVI = (B08 - B04) / (B08 + B04)   vegetation      greener  -> cooler
    NDBI = (B11 - B08) / (B11 + B08)   built-up        more built -> hotter
    NDWI = (B03 - B08) / (B03 + B08)   surface water

Scene selection is deterministic: search the configured window with the
configured cloud filter, then rank the candidates by cloud measured *inside the
AOI* from the scene classification band, because a scene-level percentage
describes a ~110 km tile and says almost nothing about a 10 km study area.

The chosen scene is exported for reuse by `albedo.py`, so both modules describe
the same day rather than silently disagreeing.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import xarray as xr

from . import config as cfg
from .common import (
    CACHE,
    ModuleResult,
    cached_json,
    cached_raster,
    open_clipped,
    padded_bbox,
    robust_range,
    sample_with_buffer,
    stac_client,
    update_bounds_json,
    write_png_overlay,
)

# Bands needed here and by albedo.py, at their native resolutions.
BAND_RESOLUTION_M = {"B02": 10, "B03": 10, "B04": 10, "B08": 10, "B11": 20, "B12": 20}


# ---------------------------------------------------------------------------
# Scene selection
# ---------------------------------------------------------------------------
def _aoi_cloud_fraction(item) -> float:
    """Percentage of AOI pixels flagged cloud/shadow/cirrus in the SCL band."""
    scl = open_clipped(item.assets["SCL"].href)
    values = np.asarray(scl.values)
    finite = values[np.isfinite(values)].astype(int)
    if finite.size == 0:
        return 100.0
    bad = np.isin(finite, cfg.S2_SCL_BAD_CLASSES).sum()
    return float(bad) / float(finite.size) * 100.0


def select_scene(result: ModuleResult) -> dict:
    """Pick the Sentinel-2 scene, caching the decision (id + why) to disk."""

    def choose() -> dict:
        catalog = stac_client()
        search = catalog.search(
            collections=[cfg.S2_COLLECTION],
            bbox=padded_bbox(),
            datetime=cfg.S2_DATE_WINDOW,
            query={"eo:cloud_cover": {"lt": cfg.S2_SCENE_CLOUD_MAX}},
        )
        items = list(search.item_collection())
        if not items:
            raise RuntimeError(
                f"no {cfg.S2_COLLECTION} scene in {cfg.S2_DATE_WINDOW} "
                f"under {cfg.S2_SCENE_CLOUD_MAX}% cloud"
            )

        candidates = []
        for item in items:
            try:
                aoi_cloud = _aoi_cloud_fraction(item)
            except Exception as exc:  # a single unreadable SCL must not stop the search
                candidates.append({
                    "id": item.id, "datetime": item.properties["datetime"],
                    "scene_cloud": item.properties.get("eo:cloud_cover"),
                    "aoi_cloud": None, "error": f"{type(exc).__name__}: {exc}",
                })
                continue
            candidates.append({
                "id": item.id, "datetime": item.properties["datetime"],
                "scene_cloud": item.properties.get("eo:cloud_cover"),
                "aoi_cloud": aoi_cloud, "error": None,
            })

        usable = [c for c in candidates if c["aoi_cloud"] is not None]
        if not usable:
            raise RuntimeError("every candidate scene failed the AOI cloud check")
        best = min(usable, key=lambda c: c["aoi_cloud"])
        return {"chosen": best, "candidates": candidates}

    decision = cached_json("s2_scene_choice", choose)
    best = decision["chosen"]
    result.provenance["sentinel2_scene"] = best["id"]
    result.provenance["sentinel2_datetime"] = best["datetime"]
    result.provenance["sentinel2_scene_cloud_pct"] = best["scene_cloud"]
    result.provenance["sentinel2_aoi_cloud_pct"] = round(best["aoi_cloud"], 3)
    result.provenance["sentinel2_candidates"] = decision["candidates"]
    return decision


def _item_by_id(item_id: str):
    catalog = stac_client()
    search = catalog.search(collections=[cfg.S2_COLLECTION], ids=[item_id])
    items = list(search.item_collection())
    if not items:
        raise RuntimeError(f"scene {item_id} no longer resolvable in the STAC catalogue")
    return items[0]


def load_band(item_id: str, band: str, like: xr.DataArray | None = None) -> xr.DataArray:
    """Surface reflectance for one band, cached, optionally on `like`'s grid.

    B11/B12 are 20 m while B04/B08 are 10 m, so the 20 m bands are resampled
    onto the 10 m grid before any arithmetic — otherwise the index maths would
    silently broadcast mismatched shapes.
    """
    suffix = "_10m" if (like is not None and BAND_RESOLUTION_M[band] != 10) else ""

    def build() -> xr.DataArray:
        item = _item_by_id(item_id)
        da = open_clipped(item.assets[band].href) / cfg.S2_REFLECTANCE_SCALE
        if like is not None and da.shape != like.shape:
            da = da.rio.reproject_match(like)
        return da.rio.write_nodata(np.nan)

    return cached_raster(f"s2_{item_id}_{band}{suffix}", build)


def _masked_index(numerator: xr.DataArray, denominator: xr.DataArray,
                  like: xr.DataArray) -> xr.DataArray:
    """Normalised difference, guarded against a zero denominator.

    Georeferencing is re-stamped from `like` because xarray arithmetic and
    masking can drop the spatial_ref coordinate.
    """
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = numerator / denominator
    out = ratio.where(np.abs(denominator) >= 1e-9)
    return (out.rio.write_crs(like.rio.crs)
               .rio.write_transform(like.rio.transform())
               .rio.write_nodata(np.nan))


def build_index_rasters(item_id: str, scl_mask: xr.DataArray | None = None) -> dict:
    """NDVI, NDBI and NDWI as cached rasters on the common 10 m grid."""
    b04 = load_band(item_id, "B04")
    b03 = load_band(item_id, "B03", like=b04)
    b08 = load_band(item_id, "B08", like=b04)
    b11 = load_band(item_id, "B11", like=b04)

    def masked(da: xr.DataArray) -> xr.DataArray:
        return da if scl_mask is None else da.where(~scl_mask)

    return {
        "ndvi": cached_raster(
            f"s2_{item_id}_ndvi", lambda: masked(_masked_index(b08 - b04, b08 + b04, b04))),
        "ndbi": cached_raster(
            f"s2_{item_id}_ndbi", lambda: masked(_masked_index(b11 - b08, b11 + b08, b04))),
        "ndwi": cached_raster(
            f"s2_{item_id}_ndwi", lambda: masked(_masked_index(b03 - b08, b03 + b08, b04))),
    }


def cloud_mask(item_id: str, like: xr.DataArray) -> xr.DataArray:
    """Boolean raster, True where the SCL band says cloud, shadow or cirrus."""
    def build() -> xr.DataArray:
        item = _item_by_id(item_id)
        scl = open_clipped(item.assets["SCL"].href)
        if scl.shape != like.shape:
            scl = scl.rio.reproject_match(like)
        bad = xr.zeros_like(scl, dtype="uint8")
        for klass in cfg.S2_SCL_BAD_CLASSES:
            bad = bad | (scl.round() == klass)
        return bad.rio.write_crs(like.rio.crs).rio.write_nodata(255)

    return cached_raster(f"s2_{item_id}_cloudmask", build).astype(bool)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def extract(points: pd.DataFrame) -> tuple[pd.DataFrame, ModuleResult]:
    result = ModuleResult(name="sentinel2_indices")
    out = pd.DataFrame(index=points.index)

    try:
        decision = select_scene(result)
    except Exception as exc:
        result.fail(f"scene selection failed: {type(exc).__name__}: {exc}")
        for base in ("ndvi", "ndbi", "ndwi"):
            for suffix in ("point", f"mean_{cfg.BUFFER_RADIUS_M}m", f"std_{cfg.BUFFER_RADIUS_M}m"):
                out[f"{base}_{suffix}"] = np.nan
        result.columns = list(out.columns)
        return out, result

    item_id = decision["chosen"]["id"]
    print(f"  scene {item_id}")
    print(f"    {decision['chosen']['datetime'][:10]}  "
          f"scene cloud {decision['chosen']['scene_cloud']:.2f}%  "
          f"AOI cloud {decision['chosen']['aoi_cloud']:.2f}%")

    reference = load_band(item_id, "B04")
    try:
        mask = cloud_mask(item_id, reference)
    except Exception as exc:
        result.fail(f"cloud mask unavailable, indices left unmasked: {type(exc).__name__}: {exc}")
        mask = None

    rasters = build_index_rasters(item_id, mask)

    lons = points["Longitude"].to_numpy()
    lats = points["Latitude"].to_numpy()
    radius = cfg.BUFFER_RADIUS_M

    for name, raster in rasters.items():
        try:
            point, mean, std = sample_with_buffer(raster, lons, lats, radius)
        except Exception as exc:
            result.fail(f"{name} sampling failed: {type(exc).__name__}: {exc}")
            point = mean = std = np.full(len(points), np.nan)
        out[f"{name}_point"] = point
        out[f"{name}_mean_{radius}m"] = mean
        out[f"{name}_std_{radius}m"] = std
        print(f"    {name}: {int(np.isnan(point).sum()):,} points NaN "
              f"(cloud-masked or outside coverage)")

    # --- web overlays -------------------------------------------------------
    for name, cmap, reverse in (("ndvi", "RdYlGn", False), ("ndbi", "RdYlBu", True)):
        try:
            lo, hi = robust_range(rasters[name])
            bounds = write_png_overlay(
                rasters[name], cfg.WEB_LAYERS_DIR / f"{name}.png", cmap, lo, hi, reverse)
            update_bounds_json(name, bounds)
        except Exception as exc:
            result.fail(f"{name} PNG export failed: {type(exc).__name__}: {exc}")

    result.columns = list(out.columns)
    result.provenance["sentinel2_bands"] = ["B03", "B04", "B08", "B11"]
    result.provenance["sentinel2_cloud_masked"] = mask is not None
    return out, result
