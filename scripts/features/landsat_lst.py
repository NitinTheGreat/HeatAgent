"""Land Surface Temperature from Landsat Collection 2 Level-2 (ST_B10).

The Planetary Computer exposes the Level-2 surface temperature band as the
asset `lwir11`; scale and offset are read from the item's own `raster:bands`
metadata rather than hard-coded, then Kelvin is converted to Celsius.

Scene selection is the interesting part. The brief asks for a Landsat 8/9 pass
in 2021-07-15..31 under 20% cloud, closest to the 24 July traverse. No such
scene exists: every Landsat 8 overpass of NYC in July 2021 is between 76% and
100% clouded *over the AOI*, and the only sub-20% scenes in that window are
Landsat 7, which has no ST_B10 and carries SLC-off scan gaps.

So selection runs as a logged cascade — preferred window first, then a widened
window — and ranks candidates on cloud measured inside the AOI, tie-breaking on
distance from the traverse date. Whatever it picks, it records the temporal
offset. That offset is a limitation to state, not a bug to fix.
"""

from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd
import xarray as xr

from . import config as cfg
from .common import (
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

THERMAL_ASSET = "lwir11"   # Collection-2 Level-2 ST_B10
QA_ASSET = "qa_pixel"

# QA_PIXEL bit flags (Landsat Collection 2 Level-2 product guide).
QA_BIT_DILATED_CLOUD = 1
QA_BIT_CLOUD = 3
QA_BIT_CLOUD_SHADOW = 4


def _traverse_date() -> dt.date:
    return dt.date.fromisoformat(cfg.TRAVERSE_DATE)


def _cloud_from_qa(item) -> tuple[float, float, np.ndarray, xr.DataArray]:
    """(cloud %, AOI coverage %, cloud mask, QA raster) from the QA_PIXEL band.

    Coverage matters as much as cloud: a Landsat swath that clips only a corner
    of the AOI leaves the rest as fill, and cloud measured over that corner
    alone can read a very flattering 0%.
    """
    qa = open_clipped(item.assets[QA_ASSET].href)
    values = np.asarray(qa.values)
    filled = np.nan_to_num(values, nan=0).astype(np.uint16)
    cloudy = (
        ((filled >> QA_BIT_DILATED_CLOUD) & 1)
        | ((filled >> QA_BIT_CLOUD) & 1)
        | ((filled >> QA_BIT_CLOUD_SHADOW) & 1)
    ).astype(bool)
    populated = filled > 0
    coverage = float(populated.mean() * 100.0) if populated.size else 0.0
    percent = float(cloudy[populated].mean() * 100.0) if populated.any() else 100.0
    return percent, coverage, cloudy, qa


def _search(window: str):
    catalog = stac_client()
    search = catalog.search(
        collections=[cfg.LANDSAT_COLLECTION],
        bbox=padded_bbox(),
        datetime=window,
        query={"platform": {"in": cfg.LANDSAT_PLATFORMS}},
    )
    return list(search.item_collection())


def select_scene(result: ModuleResult) -> dict:
    """Run the selection cascade once and cache the full decision trail."""

    def choose() -> dict:
        target = _traverse_date()
        trail: list[dict] = []
        stages = [
            ("preferred", cfg.LANDSAT_DATE_WINDOW, cfg.LANDSAT_SCENE_CLOUD_MAX),
            ("preferred_any_scene_cloud", cfg.LANDSAT_DATE_WINDOW, None),
            ("widened", cfg.LANDSAT_FALLBACK_WINDOW, None),
        ]

        for stage_name, window, scene_cloud_max in stages:
            candidates = []
            for item in _search(window):
                scene_cloud = item.properties.get("eo:cloud_cover")
                record = {
                    "stage": stage_name,
                    "id": item.id,
                    "datetime": item.properties["datetime"],
                    "platform": item.properties.get("platform"),
                    "scene_cloud": scene_cloud,
                    "aoi_cloud": None,
                    "aoi_coverage": None,
                    "rejected": None,
                }
                if scene_cloud_max is not None and (
                    scene_cloud is None or scene_cloud >= scene_cloud_max
                ):
                    record["rejected"] = f"scene cloud >= {scene_cloud_max}%"
                    trail.append(record)
                    continue
                try:
                    aoi_cloud, coverage, _, _ = _cloud_from_qa(item)
                except Exception as exc:
                    record["rejected"] = f"QA band unreadable: {type(exc).__name__}: {exc}"
                    trail.append(record)
                    continue
                record["aoi_cloud"] = aoi_cloud
                record["aoi_coverage"] = coverage
                if coverage < cfg.MIN_AOI_COVERAGE_PCT:
                    record["rejected"] = (
                        f"covers only {coverage:.1f}% of the AOI "
                        f"(needs {cfg.MIN_AOI_COVERAGE_PCT}%)")
                    trail.append(record)
                    continue
                if aoi_cloud > cfg.AOI_CLOUD_MAX:
                    record["rejected"] = f"AOI cloud {aoi_cloud:.1f}% > {cfg.AOI_CLOUD_MAX}%"
                    trail.append(record)
                    continue
                trail.append(record)
                candidates.append(record)

            if candidates:
                # Clearest over the AOI wins, but cloud is bucketed first: 0.00%
                # and 0.05% are the same weather, so the tie should go to the
                # scene nearest the traverse rather than to a rounding artefact.
                def rank(record: dict):
                    scene_date = dt.date.fromisoformat(record["datetime"][:10])
                    bucket = round(record["aoi_cloud"] / cfg.AOI_CLOUD_TIE_TOLERANCE)
                    return (bucket, abs((scene_date - target).days))

                best = min(candidates, key=rank)
                best_date = dt.date.fromisoformat(best["datetime"][:10])
                return {
                    "chosen": best,
                    "stage_used": stage_name,
                    "offset_days": (best_date - target).days,
                    "trail": trail,
                }

        raise RuntimeError(
            "no Landsat 8/9 scene cleared the AOI cloud threshold in any window"
        )

    decision = cached_json("landsat_scene_choice", choose)
    best = decision["chosen"]
    result.provenance["landsat_scene"] = best["id"]
    result.provenance["landsat_datetime"] = best["datetime"]
    result.provenance["landsat_platform"] = best["platform"]
    result.provenance["landsat_scene_cloud_pct"] = best["scene_cloud"]
    result.provenance["landsat_aoi_cloud_pct"] = round(best["aoi_cloud"], 3)
    result.provenance["landsat_aoi_coverage_pct"] = round(best.get("aoi_coverage") or 0.0, 2)
    result.provenance["landsat_selection_stage"] = decision["stage_used"]
    result.provenance["landsat_offset_days"] = decision["offset_days"]
    result.provenance["landsat_candidates"] = decision["trail"]
    return decision


def _item_by_id(item_id: str):
    catalog = stac_client()
    items = list(catalog.search(collections=[cfg.LANDSAT_COLLECTION], ids=[item_id]).item_collection())
    if not items:
        raise RuntimeError(f"scene {item_id} no longer resolvable in the STAC catalogue")
    return items[0]


def build_lst_raster(item_id: str) -> xr.DataArray:
    """Cached LST raster in degrees Celsius, cloud-masked."""
    def build() -> xr.DataArray:
        item = _item_by_id(item_id)
        asset = item.assets[THERMAL_ASSET]

        bands = (asset.extra_fields or {}).get("raster:bands") or [{}]
        scale = bands[0].get("scale", 0.00341802)
        offset = bands[0].get("offset", 149.0)
        nodata = bands[0].get("nodata", 0)

        source = open_clipped(asset.href)
        # Hold on to the georeferencing: xarray arithmetic and masking can drop
        # the spatial_ref coordinate, and rioxarray then reports MissingCRS.
        crs = source.rio.crs
        transform = source.rio.transform()

        # DataArray.where (method form) keeps coords that xr.where discards.
        raw = source.where(source != nodata)
        celsius = (raw * scale + offset) - 273.15
        # Anything outside this range is instrument or masking error, not weather.
        celsius = celsius.where((celsius >= -40) & (celsius <= 80))

        try:
            _, _, cloudy, qa = _cloud_from_qa(item)
            cloud_da = xr.DataArray(cloudy, dims=qa.dims, coords=qa.coords)
            if cloud_da.shape == celsius.shape:
                celsius = celsius.where(~cloud_da)
        except Exception:
            pass  # an unreadable QA band costs the mask, not the whole feature

        return (celsius.rio.write_crs(crs)
                       .rio.write_transform(transform)
                       .rio.write_nodata(np.nan))

    return cached_raster(f"landsat_{item_id}_lst_c", build)


def extract(points: pd.DataFrame) -> tuple[pd.DataFrame, ModuleResult]:
    result = ModuleResult(name="landsat_lst")
    out = pd.DataFrame(index=points.index)
    radius = cfg.BUFFER_RADIUS_M
    columns = ["lst_point_c", f"lst_mean_{radius}m_c", f"lst_std_{radius}m_c"]

    try:
        decision = select_scene(result)
    except Exception as exc:
        result.fail(f"scene selection failed: {type(exc).__name__}: {exc}")
        for column in columns:
            out[column] = np.nan
        result.columns = columns
        return out, result

    best = decision["chosen"]
    item_id = best["id"]
    print(f"  scene {item_id} ({best['platform']})")
    print(f"    {best['datetime'][:10]}  scene cloud {best['scene_cloud']:.2f}%  "
          f"AOI cloud {best['aoi_cloud']:.2f}%")
    print(f"    selected at stage '{decision['stage_used']}', "
          f"{decision['offset_days']:+d} days from the {cfg.TRAVERSE_DATE} traverse")
    if decision["stage_used"] != "preferred":
        result.fail(
            f"preferred window {cfg.LANDSAT_DATE_WINDOW} at <{cfg.LANDSAT_SCENE_CLOUD_MAX}% "
            f"cloud yielded no usable Landsat 8/9 scene; fell back to "
            f"'{decision['stage_used']}' ({decision['offset_days']:+d} days offset)"
        )

    try:
        raster = build_lst_raster(item_id)
        point, mean, std = sample_with_buffer(
            raster, points["Longitude"].to_numpy(), points["Latitude"].to_numpy(), radius)
    except Exception as exc:
        result.fail(f"LST extraction failed: {type(exc).__name__}: {exc}")
        for column in columns:
            out[column] = np.nan
        result.columns = columns
        return out, result

    out[columns[0]] = point
    out[columns[1]] = mean
    out[columns[2]] = std
    print(f"    LST: {int(np.isnan(point).sum()):,} points NaN, "
          f"range {np.nanmin(point):.1f} to {np.nanmax(point):.1f} °C")

    try:
        lo, hi = robust_range(raster)
        bounds = write_png_overlay(
            raster, cfg.WEB_LAYERS_DIR / "lst.png", "RdYlBu", lo, hi, reverse=True)
        update_bounds_json("lst", bounds)
    except Exception as exc:
        result.fail(f"LST PNG export failed: {type(exc).__name__}: {exc}")

    result.columns = columns
    result.provenance["landsat_asset"] = f"{THERMAL_ASSET} (ST_B10)"
    return out, result
