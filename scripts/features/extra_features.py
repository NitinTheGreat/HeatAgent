"""Two domain-motivated features the spectral indices cannot see.

    dist_to_major_road_m   metres to the nearest motorway/trunk/primary/secondary road
    elevation_m            terrain height above sea level

**Why roads.** Vegetation and built-up indices describe what a surface *is*, not what
happens on it. Major roads carry the traffic that dumps waste heat directly into the
street, and their asphalt has high thermal mass, so a corridor stays warm well after
sunset. Distance to the nearest major road is a cheap proxy for both.

It is only a proxy, and a partial one. The larger anthropogenic term — NYC's district
steam system, air-conditioning condensers rejecting indoor heat onto the street,
subway grate venting, building exhaust — is invisible to optical and thermal satellite
imagery and is not modelled anywhere in this project. It stays a stated residual, and
the Phase 3 report says so rather than pretending road distance covers it.

**Why elevation.** Air drains downhill and pools in low ground, and exposure changes
with height, so terrain modulates local temperature independently of land cover. The
Bronx ridgelines rise ~70 m above the Harlem River flats within this AOI, which is
enough to matter.

Roads come from a fresh Overpass query cached beside the Phase 2 water and park
extracts: Phase 2 only ever fetched polygon layers, so no road geometry existed to
reuse. Elevation comes from the Copernicus 30 m DEM on the Planetary Computer, with
the Open-Elevation public API as a logged fallback.
"""

from __future__ import annotations

import json

import geopandas as gpd
import numpy as np
import pandas as pd
import requests
import xarray as xr
from shapely.geometry import LineString

from . import config as cfg
from .common import (
    CACHE,
    ModuleResult,
    cached_raster,
    open_clipped,
    padded_bbox,
    robust_range,
    sample_with_buffer,
    stac_client,
    update_bounds_json,
    write_png_overlay,
)

FEATURE_COLUMNS = ["dist_to_major_road_m", "elevation_m"]

# Nearest road may sit outside the AOI, so query a wider box than we sample.
SEARCH_PAD_DEG = 0.03

MAJOR_ROAD_CLASSES = [
    "motorway", "trunk", "primary", "secondary",
    "motorway_link", "trunk_link", "primary_link", "secondary_link",
]

DEM_COLLECTIONS = ["cop-dem-glo-30", "nasadem"]
OPEN_ELEVATION_URL = "https://api.open-elevation.com/api/v1/lookup"
OPEN_ELEVATION_BATCH = 200


# ---------------------------------------------------------------------------
# 1a. Distance to major roads
# ---------------------------------------------------------------------------
def _overpass_roads_query() -> str:
    west, south, east, north = padded_bbox()
    box = (f"({south - SEARCH_PAD_DEG},{west - SEARCH_PAD_DEG},"
           f"{north + SEARCH_PAD_DEG},{east + SEARCH_PAD_DEG})")
    classes = "|".join(MAJOR_ROAD_CLASSES)
    return (
        f"[out:json][timeout:{cfg.OVERPASS_TIMEOUT_S}];\n"
        f'way["highway"~"^({classes})$"]{box};\n'
        "out geom;"
    )


def _fetch_roads() -> dict:
    """Raw Overpass response for major roads, cached to data/raw/osm/."""
    path = cfg.OSM_DIR / "major_roads.json"
    if path.exists():
        CACHE.hit("osm major_roads")
        return json.loads(path.read_text(encoding="utf-8"))

    CACHE.miss("osm major_roads")
    path.parent.mkdir(parents=True, exist_ok=True)
    response = requests.post(
        cfg.OVERPASS_URL,
        data={"data": _overpass_roads_query()},
        headers={"User-Agent": cfg.USER_AGENT},
        timeout=cfg.OVERPASS_TIMEOUT_S + 30,
    )
    response.raise_for_status()
    payload = response.json()
    path.write_text(json.dumps(payload), encoding="utf-8")
    return payload


def _roads_geodataframe(payload: dict) -> gpd.GeoDataFrame:
    """Overpass ways -> LineStrings in the metric CRS."""
    geometries, classes = [], []
    for element in payload.get("elements", []):
        if element.get("type") != "way":
            continue
        nodes = element.get("geometry") or []
        if len(nodes) < 2:
            continue
        try:
            geometries.append(LineString([(n["lon"], n["lat"]) for n in nodes]))
        except Exception:
            continue  # one malformed way costs a road, not the run
        classes.append((element.get("tags") or {}).get("highway"))

    gdf = gpd.GeoDataFrame({"highway": classes}, geometry=geometries, crs=cfg.WGS84)
    if gdf.empty:
        return gdf.to_crs(cfg.METRIC_CRS)
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty]
    return gdf.to_crs(cfg.METRIC_CRS)


def _export_roads_geojson(gdf: gpd.GeoDataFrame) -> int:
    out_path = cfg.WEB_LAYERS_DIR / "major_roads.geojson"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if gdf.empty:
        out_path.write_text('{"type":"FeatureCollection","features":[]}', encoding="utf-8")
        return 0

    west, south, east, north = padded_bbox()
    simplified = gdf.copy()
    simplified["geometry"] = simplified.geometry.simplify(cfg.GEOJSON_SIMPLIFY_M)
    simplified = simplified.to_crs(cfg.WGS84).cx[west:east, south:north]
    payload = json.loads(simplified[["geometry", "highway"]].to_json(drop_id=True))
    for feature in payload["features"]:
        feature["properties"] = {"c": feature["properties"].get("highway")}
    out_path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    return len(simplified)


# ---------------------------------------------------------------------------
# 1b. Elevation
# ---------------------------------------------------------------------------
def _dem_from_planetary_computer(result: ModuleResult) -> xr.DataArray | None:
    """Copernicus 30 m DEM (or NASADEM) clipped to the AOI, mosaicked and cached."""
    for collection in DEM_COLLECTIONS:
        try:
            catalog = stac_client()
            items = list(catalog.search(collections=[collection],
                                        bbox=padded_bbox()).item_collection())
            if not items:
                result.fail(f"DEM: {collection} returned no items over the AOI")
                continue

            def build(collection=collection, items=items) -> xr.DataArray:
                tiles = []
                for item in items:
                    asset = item.assets.get("data") or item.assets.get("elevation")
                    if asset is None:
                        continue
                    tiles.append(open_clipped(asset.href))
                if not tiles:
                    raise RuntimeError("no readable DEM asset on any item")
                if len(tiles) == 1:
                    dem = tiles[0]
                else:
                    # DEM tiles are 1-degree squares; the AOI can straddle two.
                    from rioxarray.merge import merge_arrays
                    dem = merge_arrays(tiles)
                crs = dem.rio.crs
                transform = dem.rio.transform()
                dem = dem.where((dem > -500) & (dem < 9000))
                return (dem.rio.write_crs(crs)
                           .rio.write_transform(transform)
                           .rio.write_nodata(np.nan))

            dem = cached_raster(f"dem_{collection}", build)
            result.provenance["elevation_source"] = (
                f"Microsoft Planetary Computer collection `{collection}`")
            result.provenance["elevation_items"] = len(items)
            print(f"  elevation: {collection}, {len(items)} tile(s)")
            return dem
        except Exception as exc:
            result.fail(f"DEM: {collection} failed: {type(exc).__name__}: {exc}")
    return None


def _elevation_from_open_elevation(points: pd.DataFrame, result: ModuleResult) -> np.ndarray:
    """Fallback: batched lookups against the public Open-Elevation API."""
    path = cfg.CACHE_DIR / "open_elevation.json"
    if path.exists():
        CACHE.hit("open-elevation")
        cached = json.loads(path.read_text(encoding="utf-8"))
        if len(cached) == len(points):
            result.provenance["elevation_source"] = "Open-Elevation API (cached)"
            return np.asarray(cached, dtype="float64")

    CACHE.miss("open-elevation")
    session = requests.Session()
    session.headers.update({"User-Agent": cfg.USER_AGENT})
    values: list[float] = []
    lats = points["Latitude"].to_numpy()
    lons = points["Longitude"].to_numpy()

    for start in range(0, len(points), OPEN_ELEVATION_BATCH):
        batch = [{"latitude": float(a), "longitude": float(b)}
                 for a, b in zip(lats[start:start + OPEN_ELEVATION_BATCH],
                                 lons[start:start + OPEN_ELEVATION_BATCH])]
        try:
            response = session.post(OPEN_ELEVATION_URL, json={"locations": batch}, timeout=120)
            response.raise_for_status()
            values.extend(float(r["elevation"]) for r in response.json()["results"])
        except Exception as exc:
            result.fail(f"open-elevation batch at {start} failed: {type(exc).__name__}: {exc}")
            values.extend([np.nan] * len(batch))
        print(f"    open-elevation: {min(start + OPEN_ELEVATION_BATCH, len(points)):,}"
              f"/{len(points):,}", end="\r")

    print()
    cfg.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(values), encoding="utf-8")
    result.provenance["elevation_source"] = "Open-Elevation API (Planetary Computer DEM unavailable)"
    return np.asarray(values, dtype="float64")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def extract(points: pd.DataFrame) -> tuple[pd.DataFrame, ModuleResult]:
    result = ModuleResult(name="extra_features")
    out = pd.DataFrame(index=points.index)

    lons = points["Longitude"].to_numpy()
    lats = points["Latitude"].to_numpy()

    # --- distance to major roads -------------------------------------------
    try:
        roads = _roads_geodataframe(_fetch_roads())
        if roads.empty:
            raise RuntimeError("Overpass returned no major road geometry")

        print(f"  major roads: {len(roads):,} ways "
              f"({', '.join(sorted(set(c for c in roads['highway'] if c)))})")

        point_gdf = gpd.GeoDataFrame(
            geometry=gpd.points_from_xy(lons, lats), crs=cfg.WGS84
        ).to_crs(cfg.METRIC_CRS).reset_index(drop=True)

        joined = gpd.sjoin_nearest(point_gdf[["geometry"]], roads[["geometry"]],
                                   how="left", distance_col="_dist")
        distances = joined.groupby(level=0)["_dist"].min().reindex(point_gdf.index).to_numpy()
        out["dist_to_major_road_m"] = distances
        print(f"    dist_to_major_road_m: median {np.nanmedian(distances):,.0f} m, "
              f"max {np.nanmax(distances):,.0f} m")

        result.provenance["roads_classes"] = MAJOR_ROAD_CLASSES
        result.provenance["roads_ways"] = int(len(roads))
        result.provenance["roads_source"] = f"OpenStreetMap via Overpass ({cfg.OVERPASS_URL})"
        try:
            result.provenance["roads_web_features"] = _export_roads_geojson(roads)
        except Exception as exc:
            result.fail(f"major_roads.geojson export failed: {type(exc).__name__}: {exc}")
    except Exception as exc:
        result.fail(f"road distance failed: {type(exc).__name__}: {exc}")
        out["dist_to_major_road_m"] = np.nan

    # --- elevation ----------------------------------------------------------
    dem = _dem_from_planetary_computer(result)
    if dem is not None:
        try:
            point_value, buffer_mean, _ = sample_with_buffer(
                dem, lons, lats, cfg.BUFFER_RADIUS_M)
            # The DEM is 30 m and the points sit on streets; where a point lands
            # on a nodata cell the local buffer mean is the honest stand-in.
            elevation = np.where(np.isnan(point_value), buffer_mean, point_value)
            out["elevation_m"] = elevation
            print(f"    elevation_m: {np.nanmin(elevation):.1f} to "
                  f"{np.nanmax(elevation):.1f} m, {int(np.isnan(elevation).sum()):,} NaN")
            try:
                lo, hi = robust_range(dem)
                bounds = write_png_overlay(
                    dem, cfg.WEB_LAYERS_DIR / "elevation.png", "terrain", lo, hi)
                update_bounds_json("elevation", bounds)
            except Exception as exc:
                result.fail(f"elevation PNG export failed: {type(exc).__name__}: {exc}")
        except Exception as exc:
            result.fail(f"DEM sampling failed: {type(exc).__name__}: {exc}")
            dem = None

    if dem is None:
        out["elevation_m"] = _elevation_from_open_elevation(points, result)
        values = out["elevation_m"].to_numpy()
        print(f"    elevation_m (fallback): {np.nanmin(values):.1f} to "
              f"{np.nanmax(values):.1f} m")

    result.columns = FEATURE_COLUMNS
    result.provenance["extra_features_rationale"] = (
        "Road distance proxies traffic waste heat and asphalt thermal mass; elevation "
        "captures cold-air drainage and exposure. Neither observes NYC's steam system, "
        "AC exhaust, or subway venting, which remain unmodelled."
    )
    return out, result
