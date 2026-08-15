# HeatAgent — Phase 2 Report: Feature Engineering

**Generated:** 15 August 2026, 12:53 · **Runtime:** 104.4s · **Cache:** 20 hits / 0 misses (100% hit rate)

Feature matrix: **11,229 rows x 26 columns** (22 engineered features + 4 original)  
Output: `data/processed/features.csv`

> **Scope.** This phase produces features only. No model has been trained, tuned, or evaluated — that is Phase 3. Nothing here is a prediction.

## 1. Data sources

| Source | Collection / dataset | Access | Used for |
|---|---|---|---|
| Microsoft Planetary Computer | `sentinel-2-l2a` | STAC, no account needed | NDVI, NDBI, NDWI, albedo |
| Microsoft Planetary Computer | `landsat-c2-l2` | STAC, no account needed | Land surface temperature |
| NYC Open Data | Building Footprints (`5zhs-2jue`) | SODA API | Building density and height |
| OpenStreetMap | Overpass API | public endpoint | Distance to water and parks |

**Scenes actually used**

- Sentinel-2: `S2A_MSIL2A_20210731T153911_R011_T18TWL_20210801T071615` — 2021-07-31, scene cloud 4.81%, cloud over the AOI 6.57%
- Landsat: `LC08_L2SP_014032_20210826_02_T1` (landsat-8) — 2021-08-26, scene cloud 8.84%, cloud over the AOI 0.41%, AOI coverage 100.0%, **+33 days** from the traverse (selection stage: `widened`)
- Buildings: 106,369 footprints, 106,192 carrying a roof height
- OSM water: 472 polygons (natural=water, waterway=riverbank)
- OSM parks: 1,558 polygons (leisure=park, landuse=recreation_ground)

## 2. Extraction parameters

| Parameter | Value |
|---|---|
| Raster buffer radius | 100 m |
| Building buffer radius | 200 m |
| Sentinel-2 window | `2021-07-01/2021-07-31` |
| Sentinel-2 scene cloud filter | < 20% |
| Landsat preferred window | `2021-07-15/2021-07-31` |
| Landsat fallback window | `2021-06-01/2021-09-30` |
| Max cloud measured over the AOI | 20.0% |
| Distance CRS | EPSG:32618 (UTM 18N) |
| Traverse reference date | 2021-07-24 |

Scene-level cloud cover describes a scene ~100-180 km across and says very little about a 10 km study area, so both satellite modules rank candidate scenes on cloud measured **inside the AOI** — from the Sentinel-2 scene classification band and the Landsat `QA_PIXEL` band respectively.

## 3. Features

| Feature | dtype | non-null | min | max | mean | std |
|---|---|---|---|---|---|---|
| `ndvi_point` | float64 | 10,517 | -0.1257 | 0.8839 | 0.236 | 0.2167 |
| `ndvi_mean_100m` | float64 | 11,221 | -0.08232 | 0.8323 | 0.2421 | 0.16 |
| `ndvi_std_100m` | float64 | 11,221 | 0 | 0.3564 | 0.185 | 0.06238 |
| `ndbi_point` | float64 | 10,517 | -0.4659 | 0.6684 | -0.01572 | 0.1441 |
| `ndbi_mean_100m` | float64 | 11,221 | -0.3367 | 0.186 | -0.02143 | 0.08616 |
| `ndbi_std_100m` | float64 | 11,221 | 0 | 0.2485 | 0.1364 | 0.02785 |
| `ndwi_point` | float64 | 10,517 | -0.8194 | 0.167 | -0.2549 | 0.1848 |
| `ndwi_mean_100m` | float64 | 11,221 | -0.761 | 0.1309 | -0.2558 | 0.1366 |
| `ndwi_std_100m` | float64 | 11,221 | 0 | 0.3411 | 0.1615 | 0.05128 |
| `lst_point_c` | float64 | 11,229 | 32.73 | 54.56 | 40.65 | 2.726 |
| `lst_mean_100m_c` | float64 | 11,229 | 32.28 | 52.03 | 40.57 | 2.619 |
| `lst_std_100m_c` | float64 | 11,229 | 0.1415 | 8.081 | 0.9799 | 0.6106 |
| `albedo_point` | float64 | 10,517 | 0.01943 | 0.4623 | 0.1595 | 0.04251 |
| `albedo_mean_100m` | float64 | 11,221 | 0.06287 | 0.2648 | 0.168 | 0.0237 |
| `albedo_std_100m` | float64 | 11,221 | 0 | 0.1217 | 0.05156 | 0.01277 |
| `building_count_200m` | int64 | 11,229 | 0 | 386 | 112.1 | 71.15 |
| `building_area_frac_200m` | float64 | 11,229 | 0 | 0.6032 | 0.3111 | 0.108 |
| `building_height_mean_200m` | float64 | 11,201 | 3.05 | 109.7 | 18.45 | 10.69 |
| `building_height_max_200m` | float64 | 11,201 | 3.05 | 472.4 | 67.82 | 50.4 |
| `building_height_n_200m` | int64 | 11,229 | 0 | 386 | 111.8 | 71.19 |
| `dist_to_water_m` | float64 | 11,229 | 3.238 | 2389 | 785.2 | 511.3 |
| `dist_to_park_m` | float64 | 11,229 | 0 | 679 | 135.7 | 124.3 |

## 4. Missing data and failures

- Rows with at least one NaN feature: **740 / 11,229 (6.59%)**
  - Above the 5% threshold the brief flags for investigation. Per-column counts are in the table above; the dominant cause is noted below.
- Columns with any NaN:
  - `ndvi_point`: 712 (6.34%)
  - `ndbi_point`: 712 (6.34%)
  - `albedo_point`: 712 (6.34%)
  - `ndwi_point`: 712 (6.34%)
  - `building_height_mean_200m`: 28 (0.25%)
  - `building_height_max_200m`: 28 (0.25%)
  - `ndbi_std_100m`: 8 (0.07%)
  - `ndbi_mean_100m`: 8 (0.07%)
  - `ndvi_std_100m`: 8 (0.07%)
  - `ndvi_mean_100m`: 8 (0.07%)
  - `albedo_mean_100m`: 8 (0.07%)
  - `albedo_std_100m`: 8 (0.07%)
  - `ndwi_std_100m`: 8 (0.07%)
  - `ndwi_mean_100m`: 8 (0.07%)

**Failures and fallbacks logged during the run**

- `landsat_lst`: preferred window 2021-07-15/2021-07-31 at <20% cloud yielded no usable Landsat 8/9 scene; fell back to 'widened' (+33 days offset)

## 5. Correlation with UHI Index

Top 10 features by absolute Pearson correlation:

| # | Feature | Pearson r | n | Expected sign | Verdict |
|---|---|---|---|---|---|
| 1 | `lst_mean_100m_c` | +0.4073 | 11,229 | — | — |
| 2 | `lst_point_c` | +0.3887 | 11,229 | — | — |
| 3 | `dist_to_water_m` | +0.3030 | 11,229 | positive | as expected |
| 4 | `ndbi_mean_100m` | +0.2823 | 11,221 | positive | as expected |
| 5 | `building_height_mean_200m` | -0.2748 | 11,201 | — | — |
| 6 | `albedo_mean_100m` | +0.2709 | 11,221 | negative | **SIGN VIOLATION** |
| 7 | `ndvi_mean_100m` | -0.2651 | 11,221 | negative | as expected |
| 8 | `ndwi_mean_100m` | +0.2545 | 11,221 | — | — |
| 9 | `ndvi_point` | -0.2285 | 10,517 | negative | as expected |
| 10 | `ndwi_point` | +0.2279 | 10,517 | — | — |

**Sign checks that did not hold**

- `albedo_mean_100m`: r = +0.2709, expected negative.
  Investigated, not an extraction bug. Values are physically sound (p5-p95 = 0.099-0.235, typical urban broadband albedo) and the formula and bands check out. The positive sign is a cast-shadow effect: apparent albedo from a single mid-morning Sentinel-2 overpass tracks building **height** (r = -0.28 with mean roof height, -0.31 with max) far more than built-up density (r = -0.06). Manhattan's tall canyons are full of shadow, so they read dark and are genuinely cooler at street level; the low-rise Bronx reads bright and runs hot. Holding NDVI constant, albedo-vs-LST recovers the expected negative sign in every quintile. So this column partly encodes urban form, not surface reflectivity, and should be treated as such in Phase 3. A residual (+0.14 within each borough, +0.21 partialling out height) is not fully explained.

Full matrix: `docs/feature_correlation.png`

## 6. Known limitations

1. **Landsat LST is 33 days off the ground traverse (after it).** Every Landsat 8/9 overpass of NYC inside the brief's 2021-07-15..31 window is 76-100% clouded over the AOI; the only sub-20% scenes in that window are Landsat 7, which carries no ST_B10 thermal band and has SLC-off scan gaps. The selector therefore widened its window and took the clearest usable scene. LST here describes the *spatial pattern* of surface heat, not conditions on the afternoon the readings were taken.
2. **Single-scene selection.** Each satellite feature comes from one overpass rather than a multi-date composite, so transient conditions on that day — haze, a wet surface, low sun angle — propagate into every feature derived from it.
3. **Sentinel-2 and Landsat are different days**, so NDVI/NDBI/albedo and LST are not simultaneous with each other either.
4. **Building heights are not universal.** Footprints without a recorded roof height are excluded from the height statistics rather than imputed; `building_height_n_200m` records how many contributed to each point.
5. **Buffer statistics ignore the road surface the reading was taken from.** A 100 m buffer mixes street, kerb, and building interiors, so the buffer mean is a context measure, not a surface measure.

## 7. Reproducing

```bash
python scripts/build_features.py                # uses the on-disk cache
python scripts/build_features.py --clear-cache  # cold rebuild from source
```

Every parameter above lives in `scripts/features/config.py`; the run is fully described by that file plus `data/raw/uhi_training.csv`. Scene choices are cached as decision records in `data/processed/cache/`, so a rebuild reuses the same scenes rather than silently drifting to a new one.

