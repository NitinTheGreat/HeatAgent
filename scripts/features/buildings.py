"""Building density and height around each measurement point.

Features, all within a 200 m radius (``config.BUILDING_BUFFER_M``):

    building_count_200m            polygons intersecting the buffer
    building_area_frac_200m        building footprint area / buffer area
    building_height_mean_200m      mean roof height, metres
    building_height_max_200m       tallest roof, metres
    building_height_n_200m         how many of those polygons carried a height

Source note. The brief names Microsoft Global ML Building Footprints *and* the
field HEIGHTROOF, but no single dataset satisfies both: the Microsoft release is
geometry only, with no height attribute at all, so every height feature would be
NaN for every point. HEIGHTROOF is NYC Open Data's own schema, and NYC Open Data
is also the footprint source the EY challenge documentation lists. It is used
here, and the substitution is recorded in the Phase 2 report.

Heights are never imputed. Polygons without one are excluded from the mean and
max, and ``building_height_n_200m`` says how many contributed.
"""

from __future__ import annotations

import json

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio.features
import rasterio.transform
import requests
import rioxarray  # noqa: F401  — registers the .rio accessor
import xarray as xr
from shapely.geometry import shape

from . import config as cfg
from .common import CACHE, ModuleResult, padded_bbox, sample_with_buffer

FOOTPRINTS_GEOJSON = cfg.BUILDINGS_DIR / "nyc_building_footprints.geojson"
COVERAGE_RESOLUTION_M = 5.0   # rasterised footprint grid used for the area fraction
WEB_MAX_BYTES = 9_000_000     # keep the browser payload sane


# ---------------------------------------------------------------------------
# Download
# ---------------------------------------------------------------------------
def _fetch_footprints() -> dict:
    """Page the NYC Open Data SODA endpoint for every footprint near the AOI."""
    west, south, east, north = padded_bbox()
    # Widen again so a 200 m buffer at the AOI edge still sees its neighbours.
    extra = cfg.BUILDING_BUFFER_M / 111_000.0 * 2
    where = (
        f"within_box(the_geom, {north + extra}, {west - extra}, "
        f"{south - extra}, {east + extra})"
    )

    features: list[dict] = []
    offset = 0
    session = requests.Session()
    session.headers.update({"User-Agent": cfg.USER_AGENT})

    while True:
        response = session.get(
            cfg.NYC_BUILDINGS_URL,
            params={
                "$select": f"the_geom,{cfg.BUILDING_HEIGHT_FIELD}",
                "$where": where,
                "$limit": cfg.NYC_BUILDINGS_PAGE_SIZE,
                "$offset": offset,
                "$order": ":id",
            },
            timeout=180,
        )
        response.raise_for_status()
        page = response.json()
        if not page:
            break
        for record in page:
            geometry = record.get("the_geom")
            if not geometry:
                continue
            raw_height = record.get(cfg.BUILDING_HEIGHT_FIELD)
            try:
                height_m = float(raw_height) * cfg.FEET_TO_METRES
                if not np.isfinite(height_m) or height_m <= 0:
                    height_m = None
            except (TypeError, ValueError):
                height_m = None
            features.append({
                "type": "Feature",
                "geometry": geometry,
                "properties": {"h": None if height_m is None else round(height_m, 2)},
            })
        offset += len(page)
        print(f"    fetched {offset:,} footprints", end="\r")
        if len(page) < cfg.NYC_BUILDINGS_PAGE_SIZE:
            break

    print(f"    fetched {len(features):,} footprints          ")
    return {"type": "FeatureCollection", "features": features}


def load_footprints() -> gpd.GeoDataFrame:
    """Footprints in the metric CRS, downloading them only on a cache miss."""
    if FOOTPRINTS_GEOJSON.exists():
        CACHE.hit("nyc building footprints")
    else:
        CACHE.miss("nyc building footprints")
        FOOTPRINTS_GEOJSON.parent.mkdir(parents=True, exist_ok=True)
        payload = _fetch_footprints()
        FOOTPRINTS_GEOJSON.write_text(json.dumps(payload), encoding="utf-8")

    payload = json.loads(FOOTPRINTS_GEOJSON.read_text(encoding="utf-8"))
    geometries, heights = [], []
    for feature in payload["features"]:
        try:
            geometries.append(shape(feature["geometry"]))
        except Exception:
            continue  # a malformed polygon costs one building, not the run
        heights.append(feature["properties"].get("h"))

    gdf = gpd.GeoDataFrame({"height_m": heights}, geometry=geometries, crs=cfg.WGS84)
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty]
    gdf["geometry"] = gdf.geometry.buffer(0)  # repair self-intersections
    return gdf.to_crs(cfg.METRIC_CRS)


# ---------------------------------------------------------------------------
# Footprint coverage raster
# ---------------------------------------------------------------------------
def _coverage_raster(gdf: gpd.GeoDataFrame) -> xr.DataArray:
    """Binary footprint raster; its buffer mean *is* the built area fraction."""
    path = cfg.CACHE_DIR / "building_coverage.tif"
    if path.exists():
        CACHE.hit("raster building_coverage")
        da = rioxarray.open_rasterio(path, masked=False, chunks=None)
        return da.isel(band=0, drop=True) if "band" in da.dims else da

    CACHE.miss("raster building_coverage")
    minx, miny, maxx, maxy = gdf.total_bounds
    res = COVERAGE_RESOLUTION_M
    width = int(np.ceil((maxx - minx) / res))
    height = int(np.ceil((maxy - miny) / res))
    transform = rasterio.transform.from_origin(minx, maxy, res, res)

    burned = rasterio.features.rasterize(
        ((geom, 1) for geom in gdf.geometry if geom is not None and not geom.is_empty),
        out_shape=(height, width),
        transform=transform,
        fill=0,
        dtype="uint8",
        all_touched=False,
    )

    da = xr.DataArray(
        burned.astype("float32"),
        dims=("y", "x"),
        coords={
            "y": maxy - (np.arange(height) + 0.5) * res,
            "x": minx + (np.arange(width) + 0.5) * res,
        },
    )
    da = da.rio.write_crs(cfg.METRIC_CRS).rio.write_transform(transform)
    cfg.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    da.rio.to_raster(path, driver="GTiff", compress="deflate")
    return da


# ---------------------------------------------------------------------------
# Web export
# ---------------------------------------------------------------------------
def _export_geojson(gdf: gpd.GeoDataFrame, result: ModuleResult) -> None:
    """Simplified footprints for the browser, thinned until they fit."""
    out_path = cfg.WEB_LAYERS_DIR / "buildings.geojson"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    west, south, east, north = padded_bbox()
    clip_box = gpd.GeoDataFrame(
        geometry=gpd.GeoSeries.from_wkt(
            [f"POLYGON(({west} {south},{east} {south},{east} {north},"
             f"{west} {north},{west} {south}))"]),
        crs=cfg.WGS84,
    ).to_crs(cfg.METRIC_CRS)

    subset = gpd.sjoin(gdf, clip_box, predicate="intersects", how="inner")
    subset = subset[["geometry", "height_m"]].copy()
    subset["area"] = subset.geometry.area

    # Drop the smallest footprints first — sheds file size long before it sheds
    # anything a reader would notice at city scale.
    for min_area in (0, 60, 120, 250, 500, 1000, 2000):
        keep = subset[subset["area"] >= min_area].copy()
        keep["geometry"] = keep.geometry.simplify(cfg.GEOJSON_SIMPLIFY_M)
        keep = keep.to_crs(cfg.WGS84)
        keep = keep[["geometry", "height_m"]]
        payload = json.loads(keep.to_json(drop_id=True))
        for feature in payload["features"]:
            height = feature["properties"].get("height_m")
            feature["properties"] = {} if height is None else {"h": round(float(height), 1)}
        text = json.dumps(payload, separators=(",", ":"))
        if len(text.encode("utf-8")) <= WEB_MAX_BYTES:
            out_path.write_text(text, encoding="utf-8")
            result.provenance["buildings_web_min_area_m2"] = min_area
            result.provenance["buildings_web_count"] = len(keep)
            print(f"    web layer: {len(keep):,} footprints "
                  f"(>= {min_area} m2), {len(text)/1e6:.1f} MB")
            return

    result.fail("could not shrink buildings.geojson below the web size budget")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def extract(points: pd.DataFrame) -> tuple[pd.DataFrame, ModuleResult]:
    result = ModuleResult(name="buildings")
    radius = cfg.BUILDING_BUFFER_M
    columns = [
        f"building_count_{radius}m",
        f"building_area_frac_{radius}m",
        f"building_height_mean_{radius}m",
        f"building_height_max_{radius}m",
        f"building_height_n_{radius}m",
    ]
    out = pd.DataFrame(index=points.index)

    try:
        buildings = load_footprints()
    except Exception as exc:
        result.fail(f"footprint load failed: {type(exc).__name__}: {exc}")
        for column in columns:
            out[column] = np.nan
        result.columns = columns
        return out, result

    with_height = int(buildings["height_m"].notna().sum())
    print(f"  {len(buildings):,} footprints, {with_height:,} with a roof height "
          f"({with_height / max(len(buildings), 1) * 100:.1f}%)")

    # --- area fraction, via the rasterised coverage grid ---------------------
    try:
        coverage = _coverage_raster(buildings)
        _, area_fraction, _ = sample_with_buffer(
            coverage, points["Longitude"].to_numpy(), points["Latitude"].to_numpy(), radius)
    except Exception as exc:
        result.fail(f"coverage rasterisation failed: {type(exc).__name__}: {exc}")
        area_fraction = np.full(len(points), np.nan)

    # --- count and heights, via a spatial join on buffered points ------------
    try:
        point_gdf = gpd.GeoDataFrame(
            {"idx": np.arange(len(points))},
            geometry=gpd.points_from_xy(points["Longitude"], points["Latitude"]),
            crs=cfg.WGS84,
        ).to_crs(cfg.METRIC_CRS)
        buffers = point_gdf.copy()
        buffers["geometry"] = buffers.geometry.buffer(radius)

        joined = gpd.sjoin(
            buildings[["geometry", "height_m"]], buffers[["geometry", "idx"]],
            predicate="intersects", how="inner",
        )
        grouped = joined.groupby("idx")["height_m"]
        counts = joined.groupby("idx").size()
        stats = pd.DataFrame({
            "count": counts,
            "h_mean": grouped.mean(),
            "h_max": grouped.max(),
            "h_n": grouped.count(),
        }).reindex(np.arange(len(points)))

        # A buffer with no buildings genuinely has zero, not "unknown".
        stats["count"] = stats["count"].fillna(0).astype(int)
        stats["h_n"] = stats["h_n"].fillna(0).astype(int)
    except Exception as exc:
        result.fail(f"spatial join failed: {type(exc).__name__}: {exc}")
        stats = pd.DataFrame({
            "count": np.full(len(points), np.nan),
            "h_mean": np.full(len(points), np.nan),
            "h_max": np.full(len(points), np.nan),
            "h_n": np.full(len(points), np.nan),
        })

    out[columns[0]] = stats["count"].to_numpy()
    out[columns[1]] = area_fraction
    out[columns[2]] = stats["h_mean"].to_numpy()
    out[columns[3]] = stats["h_max"].to_numpy()
    out[columns[4]] = stats["h_n"].to_numpy()

    print(f"    count: median {np.nanmedian(out[columns[0]]):.0f} per buffer")
    print(f"    area fraction: median {np.nanmedian(out[columns[1]]):.3f}")
    print(f"    height: {int(out[columns[2]].isna().sum()):,} points with no "
          f"height-bearing building in range")

    try:
        _export_geojson(buildings, result)
    except Exception as exc:
        result.fail(f"buildings.geojson export failed: {type(exc).__name__}: {exc}")

    result.columns = columns
    result.provenance["buildings_source"] = (
        f"NYC Open Data Building Footprints (resource {cfg.NYC_BUILDINGS_RESOURCE})")
    result.provenance["buildings_url"] = cfg.NYC_BUILDINGS_URL
    result.provenance["buildings_total"] = int(len(buildings))
    result.provenance["buildings_with_height"] = with_height
    result.provenance["buildings_height_field"] = f"{cfg.BUILDING_HEIGHT_FIELD} (feet -> metres)"
    result.provenance["buildings_coverage_res_m"] = COVERAGE_RESOLUTION_M
    return out, result
