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

# Phase 1.1 — dark-theme visualization refresh

**Date:** 15 August 2026 · **Scope:** frontend only. The data pipeline
(`fetch_dataset.py`, `eda.py`) and every Phase 1 figure are untouched; `web/index.html` is
the only file whose behaviour changed.

## What changed

The viewer was rebuilt around a dark presentation theme, which makes the warm end of the
heat ramp carry far better in a projected room than the original light layout did.

An interim revision of this phase used Mapbox GL JS on the `dark-v11` style. **That has been
removed**: Mapbox requires a per-user access token, which turned out not to be obtainable
here, and a map that cannot load is worse than a plainer map that always does. Nothing in
the repository now needs an API key, token, or account of any kind.

The page runs on **Leaflet 1.9.4 + leaflet.heat 0.2.0**, with **CARTO's `dark_all` tile
set** as the basemap — free to use with attribution and requiring no signup. `data.json`
feeds two layers:

- **Heatmap** — `leaflet.heat`, on a blue → yellow → orange → red ramp.
- **Points** — one canvas-rendered circle per reading on the same ramp, with a click popup
  giving exact latitude, longitude, UHI Index, and percentage departure from the city mean.

A toggle switches between them. The stats panel is a floating dark card over the map's
top-left corner; the Chart.js histogram below the map is dark-themed and carries the same
ramp as the map, so one color scale explains the whole page.

Two choices are worth recording:

- **The ramp reaches yellow from blue through a pale bridge, not through cyan/green.** A
  green band would be a hue the data does not mean, and the pale step lands almost exactly
  on the 1.00 city-mean, which reads naturally as the pivot between cooler and warmer.
- **The heat layer is weighted by each reading's rise above the median, not by the raw
  min–max normalized value.** A heat layer accumulates weight per pixel, so with points
  spaced evenly along traverse routes, sampling density swamped the signal and every route
  rendered one flat colour regardless of temperature. Weighting above the median makes
  brightness track heat rather than how often the vehicle drove there.

## No build step — confirmed

Still one self-contained static HTML file. Verified served with `python -m http.server 8000`
from `web/`: no npm, no bundler, no framework, no backend, no API key, and no new project
dependencies. Leaflet, leaflet.heat and Chart.js are CDN `<script>` tags, all three pinned
with SRI hashes.

## Rendering — confirmed

Loaded in headless Chrome against the local server and inspected. Both map views render:

- **Heatmap view** — the traverse routes read yellow-to-orange with distinct red cores in
  the central Bronx and near the northern tip of Manhattan.
- **Points view** — all 11,229 circles draw, with cool blues through lower and western
  Manhattan and warm oranges across the Bronx.
- **Toggle** switches cleanly and updates the button state and caption; `?view=points`
  deep-links to the points layer.
- **Stats panel** (11,229 / 0.9561 / 1.0000 / 1.0460), **legend**, and **histogram** all
  populate from `data.json`; the zoom control sits clear of the stats card.

Unlike the withdrawn Mapbox revision, this is verified end-to-end — there is no token
gate standing between the page and a rendered map, so nothing about the map is left
untested.

Two failure paths keep their explicit on-page notices instead of a blank rectangle:
`data.json` missing or the page opened over `file://`, and the CDN libraries being
unreachable.

The scope note from Phase 1 is unchanged: no feature engineering, no ML model, no satellite
imagery, and no agent logic — this phase changed presentation only.

