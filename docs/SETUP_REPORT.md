# HeatAgent — Phase 1 Setup Report

**Date:** 15 August 2026 · **Scope:** repo scaffolding, dataset acquisition, EDA, static visualization

---

## 1. Dataset source

The official EY challenge data-description page was attempted first and is **gated behind a
participant login** — the portal exposes no downloadable training CSV, so acquisition fell
through to public GitHub mirrors.

| | |
|---|---|
| **URL used** | `https://raw.githubusercontent.com/ErDipeshPaudel/EY-Open-Science-AI-Data-Challenge/main/Training_data_uhi_index_2025-02-18.csv` |
| **Why this one** | publishes the officially corrected `2025-02-18` file name, not an earlier release |
| **Fetched** | 2026-08-15 → `data/raw/uhi_training.csv` (unmodified copy) |
| **SHA-256** | `c25be1da…a08a16fb` |
| **Corroboration** | the `DhanuRedd/EY-AI-challenge-2025` mirror is **byte-identical**. The `pranamg` mirror differs (`e5955319…`), consistent with the superseded pre-correction release, and was rejected. |
| **Licence** | **Not stated by the source used** — that repo has no LICENSE file and no attribution text. A third-party mirror reproduces EY terms citing Apache 2.0, CAPA Strategies, and the Center for Open Science; that is an unverified lead, not an established licence. Details in `data/raw/DATA_SOURCES.md`. |

**Validation — all checks passed:** parses cleanly with zero parse errors · exactly 11,229 rows
(difference from the documented count: 0) · `Latitude`, `Longitude`, `UHI Index`, and `datetime`
columns all present · coordinates and target fully numeric · bounding box inside the
Bronx/Manhattan envelope · all timestamps parse to 24 July 2021.

## 2. Shape, columns, key statistics

**11,229 rows × 4 columns.**

| Column | dtype | Non-null |
|---|---|---|
| `Longitude` | float64 | 11,229 |
| `Latitude` | float64 | 11,229 |
| `datetime` | string | 11,229 |
| `UHI Index` | float64 | 11,229 |

**UHI Index** (a ratio where 1.000 = city-wide mean temperature, not a degree value):

| min | max | range | mean | median | std |
|---|---|---|---|---|---|
| 0.956122 | 1.046036 | 0.089914 | 1.000001 | 1.000237 | 0.016238 |

Percentiles: p5 0.9736 · p25 0.9886 · p75 1.0112 · p95 1.0263. The split about the mean is
near-even — 5,533 points below 1.0, 5,696 above.

**Spatial extent:** latitude 40.758792 – 40.859497, longitude −73.994457 – −73.879458 (centroid
40.8088, −73.9339). Confirmed inside the NYC Bronx/Manhattan envelope; the points trace vehicle
traverse routes through both boroughs.

**Temporal extent:** a single afternoon — 2021-07-24 15:01 to 15:59, 59 distinct minute-level
timestamps, zero unparseable values.

## 3. Data quality

- **Missing values: none.** Zero null cells across all four columns.
- **Duplicates: none.** No fully duplicated rows, and no two rows share a lat/lon pair.
- **Outliers: 11 points (0.10%)** fall outside the 1.5×IQR fence `[0.954679, 1.045074]`. These
  are mild tail values within the physically plausible range, not corrupt records, and were left
  in place.
- **No non-positive UHI Index values.**

One property worth carrying into Phase 2: the distribution is tight (std 0.0162 on a 0.0899
range), so the full min–max span compresses most of the data into the middle of any color ramp.
The map therefore clips its color domain to p5–p95 and clamps beyond it. The same tightness means
Phase 2 modelling should be judged on error relative to that 0.016 spread, not on raw RMSE.

A second caveat for later phases, not a defect: all readings come from one hour of one summer
afternoon, so the data captures a single synoptic condition. Nothing here supports seasonal or
diurnal generalization.

## 4. Visualization — verified working

`web/index.html` was served with `python -m http.server 8000` and loaded in headless Chrome.
Confirmed rendering:

- **Heatmap view** — leaflet.heat layer weighted by normalized UHI Index; hot signatures resolve
  over the South/Central Bronx and Midtown Manhattan.
- **Points view** — all 11,229 circle markers on the red-blue diverging scale, canvas-rendered;
  traverse routes are legible, with the Bronx running warm and lower/west Manhattan running cool.
- **Toggle** switches cleanly between the two layers and updates the button state and caption.
- **Chart.js histogram** (60 bins) and the **stats panel** (11,229 / 0.9561 / 1.0000 / 1.0460)
  both populate from `data.json`.

Libraries are CDN-only and SRI-pinned (Leaflet 1.9.4, leaflet.heat 0.2.0, Chart.js 4.4.1); no
build step, npm, or framework. The page needs a local static server — a `file://` origin blocks
the relative `fetch()`, and the page shows an explicit message saying so if that happens.

## 5. Scope note

Phase 1 delivered **only** repo scaffolding, dataset acquisition and validation, exploratory data
analysis, and the static viewer. Explicitly **not** in this phase and not present in the repo:

- no feature engineering or derived variables
- no ML model — no training, tuning, or evaluation
- no satellite imagery (Sentinel-2, Landsat), building footprints, or weather data
- no agent logic, planning loop, tool use, or intervention-recommendation reasoning

All of the above begin in Phase 2. `data/processed/` is intentionally empty.

## 6. Reproducing

```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
python scripts/fetch_dataset.py     # -> data/raw/uhi_training.csv
python scripts/eda.py               # -> docs/eda_summary.txt, docs/uhi_index_distribution.png, web/data.json
cd web && python -m http.server 8000
```

Git history has one commit per numbered setup step. Full EDA output: `docs/eda_summary.txt`.
Full provenance: `data/raw/DATA_SOURCES.md`.

---

# Phase 1.1 — Mapbox upgrade

**Date:** 15 August 2026 · **Scope:** frontend only. The data pipeline
(`fetch_dataset.py`, `eda.py`) and every Phase 1 figure are untouched; `web/index.html` is
the only file whose behaviour changed.

## What changed

`web/index.html` was moved off Leaflet/OSM onto **Mapbox GL JS 3.13.0** with the
`mapbox://styles/mapbox/dark-v11` base style, for a darker and more presentation-ready
look. `data.json` is converted in-browser to a GeoJSON `FeatureCollection` and used as a
single source for two layers:

- **Heatmap** — Mapbox GL's native `type: "heatmap"` (no plugin). `heatmap-weight` is
  driven by the UHI Index normalized 0–1 across the dataset min/max; `heatmap-color` is an
  `interpolate` expression over `heatmap-density`, transparent at zero density and running
  blue → yellow → orange → red.
- **Points** — `type: "circle"`, small radius, colored by the same ramp on the same
  `interpolate` expression, with a click popup giving exact latitude, longitude, UHI Index,
  and percentage departure from the city-wide mean.

A toggle switches between the two. The stats panel moved from a row above the map into a
floating dark card overlaying the map's top-left corner, and the Chart.js histogram was
restyled for the dark theme — bars carry the same ramp as the map, so one color scale
explains the whole page.

**One deviation worth stating.** The brief specified a blue → yellow → orange → red heatmap
ramp and "the same red/blue scale" for the points. Those are resolved into a *single* ramp
used everywhere, so the legend explains both layers. That ramp reaches yellow from blue
through a pale bridge rather than through cyan/green: a green band would be a hue the data
does not mean, and the pale step lands almost exactly on the 1.00 city-mean, which reads
naturally as the pivot between cooler and warmer.

## No build step — confirmed

Still one self-contained static HTML file. Verified served with
`python -m http.server 8000` from `web/` and loaded in headless Chrome: no npm, no bundler,
no framework, no backend, and no new project dependencies. Mapbox GL JS and Chart.js are
CDN `<script>` tags, both pinned with SRI hashes.

## Fallback handling — confirmed working

Tested by loading the page as committed, with `MAPBOX_TOKEN` left at
`"REPLACE_WITH_YOUR_TOKEN"`:

- The map area is replaced by a clear message — *"Add your free Mapbox token at the top of
  this file to load the map. Get one at mapbox.com"* — followed by four numbered steps
  (sign up → copy the **Default public token** → paste over the placeholder → reload).
- No blank map, no broken canvas, no console-only error.
- The histogram, the legend, and the stats panel (11,229 / 0.9561 / 1.0000 / 1.0460) still
  render, because they depend on `data.json` rather than on Mapbox. A missing token costs
  the basemap, not the page.

Three further failure paths were given the same treatment and verified: an **invalid or
revoked token** (Mapbox's 401 is caught in the map's `error` handler and reported as
*"Mapbox rejected that access token"* rather than a blank tile grid), **`data.json` missing
or the page opened over `file://`**, and **the CDN libraries being unreachable**.

## Testing caveat — read this

The page was tested **with the placeholder token and with a deliberately invalid `pk.`
token only.** This report cannot embed a real personal Mapbox token, so:

- **Verified:** the page loads, the libraries load, `data.json` parses, the histogram and
  stats panel render, the layer-toggle buttons are present and wired, and both the
  missing-token and rejected-token paths display correctly. The invalid-token test confirms
  the Mapbox code path genuinely executes — the library initialized, constructed the map,
  and issued an authenticated style request that came back 401.
- **Not verified end-to-end:** the rendered dark basemap, the heatmap layer, and the circle
  points drawing on screen. Those require a valid token, and Mapbox refuses to serve style
  or tile data without one.

The layer definitions follow Mapbox GL's documented expression syntax, but **anyone
presenting this should paste in their token and load the page once beforehand** rather than
trusting it live. The scope note from Phase 1 is unchanged: no feature engineering, no ML
model, no satellite imagery, and no agent logic — this phase changed presentation only.
