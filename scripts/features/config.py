"""Phase 2 configuration — every tunable parameter lives here.

Nothing in the feature modules hard-codes a date, threshold, or radius; they all
read from this file so a run is fully described by these constants plus the
input CSV. `as_dict()` is dumped into the Phase 2 report so any run can be
reproduced exactly.
"""

from __future__ import annotations

from pathlib import Path

# --------------------------------------------------------------------------
# Paths
# --------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = REPO_ROOT / "data" / "raw"
UHI_CSV = RAW_DIR / "uhi_training.csv"
SATELLITE_DIR = RAW_DIR / "satellite"
OSM_DIR = RAW_DIR / "osm"
BUILDINGS_DIR = RAW_DIR / "buildings"

PROCESSED_DIR = REPO_ROOT / "data" / "processed"
CACHE_DIR = PROCESSED_DIR / "cache"
FEATURES_CSV = PROCESSED_DIR / "features.csv"

DOCS_DIR = REPO_ROOT / "docs"
WEB_LAYERS_DIR = REPO_ROOT / "web" / "layers"

# --------------------------------------------------------------------------
# Area of interest — the Bronx + Manhattan traverse envelope (Phase 1 EDA),
# padded so buffer windows near the edge still see data.
# --------------------------------------------------------------------------
AOI_BBOX = (-73.994457, 40.758792, -73.879458, 40.859497)  # W, S, E, N
AOI_PAD_DEG = 0.01

# Projected CRS for anything measured in metres. UTM zone 18N covers NYC.
METRIC_CRS = "EPSG:32618"
WGS84 = "EPSG:4326"
WEB_MERCATOR = "EPSG:3857"  # PNG overlays are reprojected here for Leaflet

# --------------------------------------------------------------------------
# Extraction windows
# --------------------------------------------------------------------------
BUFFER_RADIUS_M = 100     # raster features: point value + mean/std over this radius
BUILDING_BUFFER_M = 200   # building density/height window

# --------------------------------------------------------------------------
# Ground truth reference
# --------------------------------------------------------------------------
TRAVERSE_DATE = "2021-07-24"  # the afternoon the UHI readings were collected

# --------------------------------------------------------------------------
# Satellite scene selection
# --------------------------------------------------------------------------
STAC_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"

S2_COLLECTION = "sentinel-2-l2a"
S2_DATE_WINDOW = "2021-07-01/2021-07-31"
S2_SCENE_CLOUD_MAX = 20        # eo:cloud_cover filter passed to the STAC search
S2_REFLECTANCE_SCALE = 10000   # L2A digital numbers -> surface reflectance

LANDSAT_COLLECTION = "landsat-c2-l2"
LANDSAT_PLATFORMS = ["landsat-8", "landsat-9"]  # need the ST_B10 thermal band
LANDSAT_DATE_WINDOW = "2021-07-15/2021-07-31"   # preferred window (per the brief)
LANDSAT_SCENE_CLOUD_MAX = 20
# July 2021 was persistently cloudy over NYC: no Landsat 8/9 pass in the
# preferred window is usable. If the preferred window yields nothing that clears
# AOI_CLOUD_MAX, the search widens to this window and the chosen scene is logged
# with its temporal offset. See docs/PHASE2_REPORT.md.
LANDSAT_FALLBACK_WINDOW = "2021-06-01/2021-09-30"

# Scene-level cloud cover describes a ~180 km scene and says little about a
# 10 km AOI, so scenes are ranked on cloud measured inside the AOI itself.
AOI_CLOUD_MAX = 20.0  # percent; a scene cloudier than this over the AOI is unusable

# Landsat swaths only clip part of the AOI at some path/rows. Cloud measured over
# a 2% sliver is meaningless — and scores a flattering 0% — so a scene must also
# cover most of the AOI to be considered at all.
MIN_AOI_COVERAGE_PCT = 98.0

# Cloud percentages this close together are not meaningfully different, so
# candidates are bucketed to whole percent and the tie goes to the scene nearest
# the traverse date rather than to a third decimal place.
AOI_CLOUD_TIE_TOLERANCE = 1.0

# Sentinel-2 SCL classes treated as unusable: 3 cloud shadow, 8 cloud medium
# probability, 9 cloud high probability, 10 thin cirrus.
S2_SCL_BAD_CLASSES = (3, 8, 9, 10)

# --------------------------------------------------------------------------
# Vector sources
# --------------------------------------------------------------------------
# Building footprints. The brief names Microsoft Global ML Building Footprints
# and the field HEIGHTROOF, but those two cannot both be satisfied: the Microsoft
# release carries geometry only, with no height attribute of any kind, while
# HEIGHTROOF is NYC Open Data's schema. NYC Open Data supplies both, and is the
# footprint source the EY challenge itself lists, so it is used here.
NYC_BUILDINGS_RESOURCE = "5zhs-2jue"  # NYC Open Data — Building Footprints
NYC_BUILDINGS_URL = f"https://data.cityofnewyork.us/resource/{NYC_BUILDINGS_RESOURCE}.json"
NYC_BUILDINGS_PAGE_SIZE = 5000
BUILDING_HEIGHT_FIELD = "height_roof"  # feet in the source; converted to metres
FEET_TO_METRES = 0.3048

# OpenStreetMap. The brief prefers a pre-downloaded Geofabrik extract over
# Overpass to dodge rate limits; the AOI is small enough that one Overpass query
# per layer returns in seconds, and the response is cached to disk so re-runs
# never hit the network at all. Same outcome, ~700 MB less download.
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
OVERPASS_TIMEOUT_S = 200
OSM_WATER_TAGS = [("natural", "water"), ("waterway", "riverbank")]
OSM_PARK_TAGS = [("leisure", "park"), ("landuse", "recreation_ground")]

USER_AGENT = "HeatAgent/0.2 (research project; phase 2 feature engineering)"

# --------------------------------------------------------------------------
# Web export
# --------------------------------------------------------------------------
PNG_MAX_DIM = 1600          # downsample raster overlays to at most this many pixels
GEOJSON_SIMPLIFY_M = 3.0    # geometry simplification tolerance, metres


def as_dict() -> dict:
    """Every configured parameter, for logging into the report."""
    return {
        k: (str(v) if isinstance(v, Path) else v)
        for k, v in globals().items()
        if k.isupper() and not k.startswith("_")
    }


def ensure_dirs() -> None:
    for d in (SATELLITE_DIR, OSM_DIR, BUILDINGS_DIR, CACHE_DIR, DOCS_DIR, WEB_LAYERS_DIR):
        d.mkdir(parents=True, exist_ok=True)
