"""Shared plumbing for the Phase 2 feature modules.

Three jobs:

* **Caching** — every network fetch and every derived raster is written to disk
  and reused. `CACHE` counts hits and misses so the orchestrator can report a
  cache hit rate.
* **Sampling** — `sample_with_buffer` turns a raster into three columns per
  point (value at the point, mean and std over a circular buffer). It is fully
  vectorised; the per-point loop version took minutes for 11,229 points.
* **Export** — reproject a raster to Web Mercator and write a transparent PNG
  plus its bounds, ready for a Leaflet `ImageOverlay`.
"""

from __future__ import annotations

import json
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

import numpy as np
import pyproj
import rioxarray  # noqa: F401  — registers the .rio accessor on xarray objects
import xarray as xr

from . import config as cfg


# ---------------------------------------------------------------------------
# Cache accounting
# ---------------------------------------------------------------------------
@dataclass
class CacheStats:
    hits: int = 0
    misses: int = 0
    notes: list[str] = field(default_factory=list)

    def hit(self, what: str) -> None:
        self.hits += 1
        self.notes.append(f"HIT  {what}")

    def miss(self, what: str) -> None:
        self.misses += 1
        self.notes.append(f"MISS {what}")

    @property
    def rate(self) -> float:
        total = self.hits + self.misses
        return (self.hits / total * 100.0) if total else 0.0

    def reset(self) -> None:
        self.hits = self.misses = 0
        self.notes.clear()


CACHE = CacheStats()


# ---------------------------------------------------------------------------
# Failure accounting — a module never raises for a bad tile or an uncovered
# point; it records the problem and carries on.
# ---------------------------------------------------------------------------
@dataclass
class ModuleResult:
    name: str
    columns: list[str] = field(default_factory=list)
    failures: list[str] = field(default_factory=list)
    provenance: dict = field(default_factory=dict)

    def fail(self, message: str) -> None:
        self.failures.append(message)


# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------
def padded_bbox() -> tuple[float, float, float, float]:
    w, s, e, n = cfg.AOI_BBOX
    p = cfg.AOI_PAD_DEG
    return (w - p, s - p, e + p, n + p)


def stac_client():
    """Planetary Computer STAC client. No account, key, or signup is needed."""
    import planetary_computer as pc
    import pystac_client

    return pystac_client.Client.open(cfg.STAC_URL, modifier=pc.sign_inplace)


def open_clipped(href: str, bbox: tuple | None = None) -> xr.DataArray:
    """Open a remote COG and clip it to the AOI, returning a 2-D DataArray."""
    bbox = bbox or padded_bbox()
    da = rioxarray.open_rasterio(href, masked=True, chunks=None)
    da = da.rio.clip_box(*bbox, crs=cfg.WGS84)
    if "band" in da.dims:
        da = da.isel(band=0, drop=True)
    return da


def cached_raster(name: str, build) -> xr.DataArray:
    """Return raster `name` from data/processed/cache, building it if absent.

    `build` is a zero-argument callable returning a DataArray; it only runs on a
    cache miss, so a second run of the pipeline touches no network at all.
    """
    path = cfg.CACHE_DIR / f"{name}.tif"
    if path.exists():
        CACHE.hit(f"raster {name}")
        da = rioxarray.open_rasterio(path, masked=True, chunks=None)
        if "band" in da.dims:
            da = da.isel(band=0, drop=True)
        return da

    CACHE.miss(f"raster {name}")
    da = build()
    path.parent.mkdir(parents=True, exist_ok=True)
    da.rio.to_raster(path, driver="GTiff", compress="deflate")
    return da


def cached_json(name: str, build) -> dict:
    """Same contract as `cached_raster`, for JSON payloads."""
    path = cfg.CACHE_DIR / f"{name}.json"
    if path.exists():
        CACHE.hit(f"json {name}")
        return json.loads(path.read_text(encoding="utf-8"))

    CACHE.miss(f"json {name}")
    payload = build()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")
    return payload


# ---------------------------------------------------------------------------
# Point sampling
# ---------------------------------------------------------------------------
def _rowcol(da: xr.DataArray, lons: np.ndarray, lats: np.ndarray):
    """Fractional (row, col) of each lon/lat inside `da`'s grid."""
    transform = da.rio.transform()
    if abs(transform.b) > 1e-12 or abs(transform.d) > 1e-12:
        raise ValueError("rotated rasters are not supported")

    tf = pyproj.Transformer.from_crs(cfg.WGS84, da.rio.crs, always_xy=True)
    x, y = tf.transform(lons, lats)
    col = (x - transform.c) / transform.a
    row = (y - transform.f) / transform.e   # transform.e is negative (north-up)
    return row, col


MAX_BUFFER_RADIUS_PX = 512  # guardrail: a disc wider than this is a unit mistake


def _disc_offsets(resolution_m: float, radius_m: float):
    """Integer (dy, dx) offsets of every pixel whose centre lies in the disc."""
    r_px = max(1, int(np.ceil(radius_m / resolution_m)))
    if r_px > MAX_BUFFER_RADIUS_PX:
        # Reached only if a raster's pixel size is not in metres. Without this
        # the mgrid below silently tries to allocate terabytes.
        raise ValueError(
            f"buffer radius {radius_m} m is {r_px} px at {resolution_m} m/px — "
            "the raster's units are probably degrees, not metres"
        )
    dy, dx = np.mgrid[-r_px:r_px + 1, -r_px:r_px + 1]
    inside = (dy.astype(float) ** 2 + dx.astype(float) ** 2) * resolution_m ** 2 <= radius_m ** 2
    return dy[inside].ravel(), dx[inside].ravel()


def sample_with_buffer(
    da: xr.DataArray,
    lons: np.ndarray,
    lats: np.ndarray,
    radius_m: float = cfg.BUFFER_RADIUS_M,
):
    """Sample `da` at each point and over a circular buffer around it.

    Returns (point_value, buffer_mean, buffer_std), each an array of length
    len(lons). Points outside the raster, and buffer pixels that fall outside
    it or are masked, contribute NaN rather than raising.

    `radius_m` is metres, so a raster whose pixels are degrees (a DEM served in
    EPSG:4326, say) is reprojected to the metric CRS first. Sampling it as-is
    would read the radius as 100 *degrees* worth of pixels.
    """
    if da.rio.crs is not None and da.rio.crs.is_geographic:
        da = da.rio.reproject(cfg.METRIC_CRS)

    arr = np.asarray(da.values, dtype="float64")
    height, width = arr.shape
    row_f, col_f = _rowcol(da, np.asarray(lons), np.asarray(lats))
    row = np.floor(row_f).astype(np.int64)
    col = np.floor(col_f).astype(np.int64)

    # --- value at the point ---
    point = np.full(row.shape, np.nan)
    inside = (row >= 0) & (row < height) & (col >= 0) & (col < width)
    point[inside] = arr[row[inside], col[inside]]

    # --- circular buffer statistics ---
    resolution = abs(da.rio.transform().a)
    dy, dx = _disc_offsets(resolution, radius_m)

    rows = row[:, None] + dy[None, :]
    cols = col[:, None] + dx[None, :]
    valid = (rows >= 0) & (rows < height) & (cols >= 0) & (cols < width)
    window = arr[np.clip(rows, 0, height - 1), np.clip(cols, 0, width - 1)]
    window[~valid] = np.nan

    with warnings.catch_warnings():
        # An all-NaN window is an expected outcome (cloud, edge of coverage),
        # not something to shout about — it becomes NaN and is counted later.
        warnings.simplefilter("ignore", RuntimeWarning)
        mean = np.nanmean(window, axis=1)
        std = np.nanstd(window, axis=1)

    return point, mean, std


# ---------------------------------------------------------------------------
# Web export
# ---------------------------------------------------------------------------
def write_png_overlay(
    da: xr.DataArray,
    out_png: Path,
    cmap_name: str,
    vmin: float,
    vmax: float,
    reverse: bool = False,
) -> dict:
    """Write `da` as a transparent PNG in Web Mercator, and return its bounds.

    Leaflet's ImageOverlay stretches an image across the *projected* rectangle
    between two lat/lngs, so the raster is reprojected to EPSG:3857 first —
    dropping it in unprojected would skew it noticeably over this latitude span.
    """
    import matplotlib
    import matplotlib.pyplot as plt

    merc = da.rio.reproject(cfg.WEB_MERCATOR)
    arr = np.asarray(merc.values, dtype="float64")
    nodata = merc.rio.nodata
    if nodata is not None and not np.isnan(nodata):
        arr = np.where(arr == nodata, np.nan, arr)

    # Downsample for the browser; full resolution is not needed for an overlay.
    step = max(1, int(np.ceil(max(arr.shape) / cfg.PNG_MAX_DIM)))
    if step > 1:
        arr = arr[::step, ::step]

    cmap = matplotlib.colormaps[cmap_name + ("_r" if reverse else "")].copy()
    cmap.set_bad((0, 0, 0, 0))
    norm = matplotlib.colors.Normalize(vmin=vmin, vmax=vmax, clip=True)
    rgba = cmap(norm(np.ma.masked_invalid(arr)))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    plt.imsave(out_png, rgba)

    # Bounds: corners of the Web Mercator extent, expressed as lat/lng.
    left, bottom, right, top = merc.rio.bounds()
    tf = pyproj.Transformer.from_crs(cfg.WEB_MERCATOR, cfg.WGS84, always_xy=True)
    west, south = tf.transform(left, bottom)
    east, north = tf.transform(right, top)
    return {
        "south": float(south), "west": float(west),
        "north": float(north), "east": float(east),
        "vmin": float(vmin), "vmax": float(vmax),
    }


def update_bounds_json(layer: str, payload: dict) -> None:
    """Merge one layer's bounds into web/layers/bounds.json."""
    path = cfg.WEB_LAYERS_DIR / "bounds.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    existing = {}
    if path.exists():
        try:
            existing = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = {}
    existing[layer] = payload
    path.write_text(json.dumps(existing, indent=2), encoding="utf-8")


def robust_range(da: xr.DataArray, lo_pct: float = 2.0, hi_pct: float = 98.0):
    """Percentile range for colour scaling, so a few outliers do not flatten it."""
    values = np.asarray(da.values, dtype="float64").ravel()
    values = values[np.isfinite(values)]
    if values.size == 0:
        return 0.0, 1.0
    return float(np.percentile(values, lo_pct)), float(np.percentile(values, hi_pct))


def summarise(name: str, arrays: Iterable[np.ndarray]) -> str:
    """One-line NaN report used by the modules' console output."""
    parts = []
    for label, arr in arrays:
        nan = int(np.isnan(arr).sum())
        parts.append(f"{label}: {nan:,} NaN")
    return f"  {name} — " + ", ".join(parts)
