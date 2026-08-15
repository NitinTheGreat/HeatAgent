"""Distance from each point to the nearest water body and the nearest park.

    dist_to_water_m   metres to the nearest water polygon
    dist_to_park_m    metres to the nearest park polygon

Both are computed in UTM 18N (EPSG:32618) so the numbers are true metres rather
than degrees. A point inside a polygon gets 0 — that is the honest answer for a
reading taken inside a park, and it keeps the feature monotonic.

Source note. The brief prefers a pre-downloaded Geofabrik extract over Overpass
to avoid rate limits. The AOI here is about 11 x 13 km, small enough that one
Overpass query per layer returns in a couple of seconds, and the raw response is
cached to ``data/raw/osm/`` so re-runs never touch the network. That achieves
the same goal without a ~700 MB state-wide download; the substitution is
recorded in the Phase 2 report.
"""

from __future__ import annotations

import json

import geopandas as gpd
import numpy as np
import pandas as pd
import requests
from shapely.geometry import MultiPolygon, Polygon

from . import config as cfg
from .common import CACHE, ModuleResult, padded_bbox

# Nearest feature may sit outside the AOI, so query a wider box than we sample.
SEARCH_PAD_DEG = 0.05


def _overpass_query(tags: list[tuple[str, str]]) -> str:
    west, south, east, north = padded_bbox()
    south -= SEARCH_PAD_DEG
    west -= SEARCH_PAD_DEG
    north += SEARCH_PAD_DEG
    east += SEARCH_PAD_DEG
    box = f"({south},{west},{north},{east})"

    clauses = []
    for key, value in tags:
        clauses.append(f'  way["{key}"="{value}"]{box};')
        clauses.append(f'  relation["{key}"="{value}"]{box};')
    return (
        f"[out:json][timeout:{cfg.OVERPASS_TIMEOUT_S}];\n"
        "(\n" + "\n".join(clauses) + "\n);\n"
        "out geom;"
    )


def _fetch(layer: str, tags: list[tuple[str, str]]) -> dict:
    """Raw Overpass response for one layer, cached to data/raw/osm/."""
    path = cfg.OSM_DIR / f"{layer}.json"
    if path.exists():
        CACHE.hit(f"osm {layer}")
        return json.loads(path.read_text(encoding="utf-8"))

    CACHE.miss(f"osm {layer}")
    path.parent.mkdir(parents=True, exist_ok=True)
    response = requests.post(
        cfg.OVERPASS_URL,
        data={"data": _overpass_query(tags)},
        headers={"User-Agent": cfg.USER_AGENT},
        timeout=cfg.OVERPASS_TIMEOUT_S + 30,
    )
    response.raise_for_status()
    payload = response.json()
    path.write_text(json.dumps(payload), encoding="utf-8")
    return payload


def _ring(geometry: list) -> Polygon | None:
    """Closed OSM node list -> Polygon, or None if it cannot form a ring."""
    if not geometry or len(geometry) < 4:
        return None
    coords = [(node["lon"], node["lat"]) for node in geometry]
    if coords[0] != coords[-1]:
        coords.append(coords[0])
    if len(coords) < 4:
        return None
    try:
        polygon = Polygon(coords)
    except Exception:
        return None
    if polygon.is_empty:
        return None
    return polygon if polygon.is_valid else polygon.buffer(0)


def _to_geodataframe(payload: dict) -> gpd.GeoDataFrame:
    """Overpass elements -> polygons in the metric CRS.

    Relation inner rings (holes) are ignored: they change a polygon's area but
    barely move its boundary, and boundary is all a distance query reads.
    """
    geometries = []
    for element in payload.get("elements", []):
        if element.get("type") == "way":
            polygon = _ring(element.get("geometry"))
            if polygon is not None:
                geometries.append(polygon)
        elif element.get("type") == "relation":
            outers = [
                _ring(member.get("geometry"))
                for member in element.get("members", [])
                if member.get("role") == "outer"
            ]
            outers = [p for p in outers if p is not None]
            if len(outers) == 1:
                geometries.append(outers[0])
            elif outers:
                geometries.append(MultiPolygon([p for p in outers if isinstance(p, Polygon)])
                                  if all(isinstance(p, Polygon) for p in outers)
                                  else outers[0])

    gdf = gpd.GeoDataFrame(geometry=geometries, crs=cfg.WGS84)
    if gdf.empty:
        return gdf.to_crs(cfg.METRIC_CRS)
    gdf = gdf[gdf.geometry.notna() & ~gdf.geometry.is_empty]
    return gdf.to_crs(cfg.METRIC_CRS)


def _export_geojson(gdf: gpd.GeoDataFrame, name: str) -> int:
    """Simplified WGS84 GeoJSON for the browser; returns the feature count."""
    out_path = cfg.WEB_LAYERS_DIR / f"{name}.geojson"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if gdf.empty:
        out_path.write_text('{"type":"FeatureCollection","features":[]}', encoding="utf-8")
        return 0

    west, south, east, north = padded_bbox()
    simplified = gdf.copy()
    simplified["geometry"] = simplified.geometry.simplify(cfg.GEOJSON_SIMPLIFY_M)
    simplified = simplified.to_crs(cfg.WGS84).cx[west:east, south:north]
    payload = json.loads(simplified.to_json(drop_id=True))
    for feature in payload["features"]:
        feature["properties"] = {}
    out_path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    return len(simplified)


def _nearest_distance(points_metric: gpd.GeoDataFrame, target: gpd.GeoDataFrame) -> np.ndarray:
    """Metres from each point to the nearest geometry in `target`."""
    if target.empty:
        return np.full(len(points_metric), np.nan)
    joined = gpd.sjoin_nearest(
        points_metric[["geometry"]], target[["geometry"]],
        how="left", distance_col="_dist",
    )
    # sjoin_nearest can emit several rows per point on exact ties.
    return joined.groupby(level=0)["_dist"].min().reindex(points_metric.index).to_numpy()


def extract(points: pd.DataFrame) -> tuple[pd.DataFrame, ModuleResult]:
    result = ModuleResult(name="osm_proximity")
    out = pd.DataFrame(index=points.index)
    columns = ["dist_to_water_m", "dist_to_park_m"]

    point_gdf = gpd.GeoDataFrame(
        geometry=gpd.points_from_xy(points["Longitude"], points["Latitude"]),
        crs=cfg.WGS84,
    ).to_crs(cfg.METRIC_CRS)
    point_gdf = point_gdf.reset_index(drop=True)

    layers = [("water", cfg.OSM_WATER_TAGS, "dist_to_water_m"),
              ("parks", cfg.OSM_PARK_TAGS, "dist_to_park_m")]

    for name, tags, column in layers:
        try:
            gdf = _to_geodataframe(_fetch(name, tags))
        except Exception as exc:
            result.fail(f"{name} fetch/parse failed: {type(exc).__name__}: {exc}")
            out[column] = np.nan
            continue

        if gdf.empty:
            result.fail(f"{name}: Overpass returned no usable polygons")
            out[column] = np.nan
            continue

        print(f"  {name}: {len(gdf):,} polygons")
        try:
            distances = _nearest_distance(point_gdf, gdf)
        except Exception as exc:
            result.fail(f"{name} nearest-distance failed: {type(exc).__name__}: {exc}")
            distances = np.full(len(points), np.nan)

        out[column] = distances
        finite = distances[np.isfinite(distances)]
        if finite.size:
            print(f"    {column}: median {np.median(finite):,.0f} m, "
                  f"max {finite.max():,.0f} m, {int((finite == 0).sum()):,} points inside")

        try:
            exported = _export_geojson(gdf, name)
            result.provenance[f"osm_{name}_web_features"] = exported
        except Exception as exc:
            result.fail(f"{name}.geojson export failed: {type(exc).__name__}: {exc}")

        result.provenance[f"osm_{name}_tags"] = [f"{k}={v}" for k, v in tags]
        result.provenance[f"osm_{name}_polygons"] = int(len(gdf))

    result.columns = columns
    result.provenance["osm_source"] = f"OpenStreetMap via Overpass API ({cfg.OVERPASS_URL})"
    result.provenance["osm_search_pad_deg"] = SEARCH_PAD_DEG
    result.provenance["osm_distance_crs"] = cfg.METRIC_CRS
    return out, result
