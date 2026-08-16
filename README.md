# HeatAgent

HeatAgent is a research project building an agentic AI system for Urban Heat Island
(UHI) prediction and cooling-intervention recommendation. Urban surfaces — asphalt,
roofing, dense masonry with little canopy — trap and re-radiate heat, leaving parts of
a city measurably hotter than their surroundings on the same afternoon. The intended
end state is a system that predicts UHI intensity at street granularity from satellite
and urban-morphology inputs, and then reasons over those predictions to recommend where
targeted cooling measures (tree canopy, reflective roofing, shade structures) would do
the most good per unit of spend.

**Phases 1–10 are complete**: the dataset, the engineered features, a spatially validated
predictive model, a deep-learning benchmark, hotspot detection with a budget-constrained
recommender, quantified impact estimates with explicit uncertainty, an agentic orchestration
layer with provenance tracking and anti-hallucination guardrails, its first validation against
live models, the ablation measuring whether the agents earn their complexity, and a three-way
comparison of orchestration strategies, and a conference-paper scaffold. **The agents earn
their keep on two of five query bands and nothing measurable on the other three**; replacing their regex routing with a real
model decision-maker wins on every query where it differs, and differs on seven of
forty-four — see [Phase 8](#82-does-the-agentic-layer-earn-its-complexity-phase-8) and
[Phase 9](#83-three-orchestration-strategies-phase-9).

The ground truth is the 2025 EY Open Science AI & Data Challenge "Cooling Urban Heat
Islands" training set: 11,229 ground-traverse UHI Index readings across the Bronx and
Manhattan, collected on 24 July 2021.

> **A note on what this system claims.** It predicts relative street-level heat and
> prioritises where cooling investment is most cost-effective. It does **not** predict the
> cooling that would actually be realised by building anything — the intervention
> coefficients are transferred from published studies in other cities and nothing here has
> been deployed or validated.

---

## Repository layout

```
heatagent/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/
│   │   ├── uhi_training.csv      ground truth + DATA_SOURCES.md (provenance)
│   │   ├── satellite/            cached rasters      (gitignored)
│   │   ├── osm/                  cached OSM extracts (gitignored)
│   │   └── buildings/            cached footprints   (gitignored)
│   └── processed/
│       ├── features.csv          Phase 2 feature matrix — the deliverable
│       └── cache/                intermediate rasters (gitignored)
├── scripts/
│   ├── fetch_dataset.py          download + validate the training data
│   ├── eda.py                    exploratory analysis, plots, web/data.json
│   ├── build_features.py         Phase 2 orchestrator
│   ├── recommend/                Phase 5 hotspots + recommendation engine
│   │   ├── interventions.py      catalogue, costs, the albedo guard
│   │   ├── hotspots.py           percentile ranking + driver split
│   │   ├── applicability.py      what is viable where
│   │   ├── optimize.py           naive / greedy / MILP allocation
│   │   └── verify_constraints.py 9 runnable constraint checks
│   ├── agents/                   Phase 7 agentic orchestration
│   │   ├── tools.py              8 typed tools over the verified pipeline
│   │   ├── provenance.py         the ledger every number must appear in
│   │   ├── agents.py             6 agents wired with LangGraph
│   │   ├── knowledge.py          retrieval over this project's own docs
│   │   ├── guardrails.py         4 anti-overclaim checks
│   │   ├── report.py             briefing + provenance appendix
│   │   ├── scripted_pipeline.py  non-agentic control condition
│   │   └── eval_queries.py       20 queries for the Phase 8 evaluation
│   ├── impact/                   Phase 6 quantified impact
│   │   ├── coefficients.py       literature values, sources, caveats
│   │   ├── conversion.py         UHI Index <-> degC regression
│   │   ├── estimate.py           the Phase 5 seam, with uncertainty
│   │   └── sensitivity.py        which assumption decides the answer
│   ├── model/                    Phase 3 modelling package
│   │   ├── config.py             block size, folds, search space
│   │   ├── prepare_data.py       drops NaN rows, defines the feature set
│   │   ├── spatial_cv.py         spatial blocking, folds, holdout
│   │   ├── train_baseline.py     mean / linear / RF / XGBoost, both protocols
│   │   ├── explain.py            SHAP attribution
│   │   └── predict_surface.py    full-AOI prediction grid
│   └── features/
│       ├── config.py             every tunable parameter, in one place
│       ├── common.py             caching, buffer sampling, web export
│       ├── sentinel2_indices.py  NDVI, NDBI, NDWI
│       ├── landsat_lst.py        land surface temperature
│       ├── albedo.py             broadband albedo (Liang 2001)
│       ├── buildings.py          building density and roof height
│       ├── osm_proximity.py      distance to water and parks
│       └── extra_features.py     distance to major roads, elevation
├── web/
│   ├── index.html                landing page, one card per phase
│   ├── common/                   shared stylesheet + nav bar
│   ├── phase1_dataset.html       Phase 1 milestone (frozen)
│   ├── phase2_features.html      Phase 2 milestone (frozen)
│   ├── phase3_model.html         Phase 3 milestone (frozen)
│   ├── phase4_comparison.html    Phase 4 milestone (frozen)
│   ├── phase5_recommendations.html  Phase 5 milestone (frozen)
│   ├── phase6_impact.html        Phase 6 milestone
│   ├── data.json                 generated by eda.py
│   └── layers/                   generated by build_features.py + model scripts
├── models/                       trained model artefacts (gitignored)
└── docs/
    ├── SETUP_REPORT.md           Phase 1 deliverable
    ├── PHASE2_REPORT.md          Phase 2 deliverable (generated)
    ├── PHASE3_REPORT.md          Phase 3 deliverable
    ├── PHASE4_REPORT.md          Phase 4 deliverable
    ├── PHASE5_REPORT.md          Phase 5 deliverable
    ├── PHASE6_REPORT.md          Phase 6 deliverable
    ├── PHASE7_REPORT.md          Phase 7 deliverable
    ├── PHASE7_1_REPORT.md        Phase 7.1 deliverable (live-model validation)
    ├── PHASE8_REPORT.md          Phase 8 deliverable (ablation study)
    ├── PHASE9_REPORT.md          Phase 9 deliverable (orchestration strategies)
    ├── PHASE10_REPORT.md         Phase 10 deliverable (the paper)
    ├── agent_runs/               briefings, ledgers, guardrail log, live results
    ├── ablation/                 Phase 8 raw results, one file per condition
    ├── coefficients_table.md     citations, formatted for the paper
    ├── eda_summary.txt           generated by eda.py
    ├── uhi_index_distribution.png
    ├── feature_correlation.png   generated by build_features.py
    ├── shap_summary.png          generated by scripts/model/explain.py
    ├── shap_importance.png       generated by scripts/model/explain.py
    ├── feature_importance.json   machine-readable, consumed by Phase 5
    └── model_results.json        every metric from the Phase 3 run
```

## Dashboard convention

Each phase gets its own page under `web/`, named `phaseN_<name>.html`. A new phase
**starts as a copy of the previous phase's page** and adds its own visuals on top, so it
inherits everything that already worked. **Once a phase is done, its page is never edited
again** — it stays a permanent, viewable snapshot of that milestone.

To add a phase:

1. `cp web/phase2_features.html web/phase3_model.html`, then build on it.
2. Add one entry to the `PHASES` array in [web/common/nav.js](web/common/nav.js) — or flip
   the existing entry's `ready` flag from `false` to `true`.
3. Add a card to [web/index.html](web/index.html) with a one-line summary and a
   "Last updated" note.

Shared styling lives in [web/common/style.css](web/common/style.css); page-specific rules
stay in that page's own `<style>` block.

---

## Setup

Requires Python 3.9+ and network access on first run.

**macOS / Linux**

```bash
git clone <this-repo> heatagent
cd heatagent
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell)**

```powershell
git clone <this-repo> heatagent
cd heatagent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Phase 1 needs only `pandas`, `numpy`, `matplotlib`. Phase 2 adds the geospatial stack:
`pystac-client`, `planetary-computer`, `rioxarray`, `xarray`, `rasterio`, `geopandas`,
`shapely`, `pyproj`, `requests`, `tqdm`, plus `scikit-learn` for Phase 3.

**Windows / GDAL note.** `rasterio` and `geopandas` need GDAL, which used to mean
conda, OSGeo4W, or hand-built wheels. It no longer does: both projects ship binary wheels
with GDAL bundled, so plain `pip install -r requirements.txt` works on Windows with no
system GDAL and no conda. This was verified on Windows 11 with Python 3.11 — rasterio
1.4.4 reports GDAL 3.10.3 from its own wheel.

If pip does try to build from source (usually an unsupported Python version, or a 32-bit
interpreter), check `python -c "import platform; print(platform.architecture(), platform.python_version())"`
first — you want 64-bit and Python 3.9–3.12. Conda is the fallback, not the default:
`conda install -c conda-forge geopandas rasterio rioxarray`.

---

## Running the pipeline

Run both scripts from the **repository root**, in this order.

### 1. Fetch the dataset

```bash
python scripts/fetch_dataset.py
```

Attempts the official EY challenge data-description page first, then falls back to
public GitHub mirrors of the corrected `Training_data_uhi_index_2025-02-18.csv`. Each
candidate is validated before it is accepted — row count against the documented 11,229,
presence of latitude / longitude / UHI Index / datetime columns, numeric coordinates, a
bounding box inside the Bronx/Manhattan envelope, and parseable timestamps. The first
candidate that passes everything is written to `data/raw/uhi_training.csv`.

The script is a no-op if the file already exists; pass `--force` to re-download. Full
provenance — exact URL, fetch date, SHA-256, cross-mirror hash comparison, and the
licence position as actually stated — is in [`data/raw/DATA_SOURCES.md`](data/raw/DATA_SOURCES.md).

### 2. Run the EDA

```bash
python scripts/eda.py
```

Prints the analysis to stdout and writes three artifacts:

| Output | Contents |
|---|---|
| `docs/eda_summary.txt` | shape, dtypes, missing counts, UHI Index stats and percentiles, bounding box, temporal extent, duplicate and outlier checks |
| `docs/uhi_index_distribution.png` | 60-bin histogram of the UHI Index |
| `web/data.json` | all 11,229 points as `{lat, lon, uhi_index}`, UHI Index rounded to 4 dp |

### 3. Build the Phase 2 features

```bash
python scripts/build_features.py
```

Enriches every one of the 11,229 points with 22 engineered features and writes
`data/processed/features.csv`, the web overlay files under `web/layers/`, and the
generated report `docs/PHASE2_REPORT.md` with `docs/feature_correlation.png`.

| Group | Features | Source |
|---|---|---|
| Spectral indices | NDVI, NDBI, NDWI — point value, 100 m mean, 100 m std | Sentinel-2 L2A |
| Surface temperature | LST in °C — point, 100 m mean, 100 m std | Landsat 8/9 Collection 2 |
| Reflectivity | Broadband albedo (Liang 2001) — point, mean, std | Sentinel-2 L2A |
| Urban form | Building count, footprint area fraction, mean/max roof height, height sample size, all within 200 m | NYC Open Data |
| Proximity | Distance to nearest water, distance to nearest park | OpenStreetMap |

No account, API key, or token is needed for any of them — Microsoft Planetary Computer,
NYC Open Data and Overpass are all open endpoints.

The first run downloads roughly 40 MB of raster and vector data and takes about 10
minutes, dominated by the ~106,000 building footprints. Everything is cached to disk, so
later runs hit the cache 100% and finish in about two minutes. Useful flags:

```bash
python scripts/build_features.py --only buildings osm_proximity   # rerun some modules
python scripts/build_features.py --clear-cache                    # cold rebuild
```

Every tunable — buffer radii, date windows, cloud thresholds, CRS — is in
[scripts/features/config.py](scripts/features/config.py), and the run is fully described
by that file plus the input CSV. Scene choices are cached as decision records, so a
rebuild reuses the same satellite scenes instead of silently drifting to new ones.

**No model is trained in this phase.** See [docs/PHASE2_REPORT.md](docs/PHASE2_REPORT.md)
for the data sources, extraction parameters, correlations against the UHI Index, and the
known limitations — in particular that the Landsat scene is 33 days after the ground
traverse because every July 2021 overpass was clouded out.

### 4. Train and evaluate the Phase 3 model

```bash
python -m scripts.model.prepare_data      # -> data/processed/model_data.csv
python -m scripts.model.train_baseline    # -> models/, docs/model_results.json  (~4 min)
python -m scripts.model.explain           # -> SHAP plots, docs/feature_importance.json
python -m scripts.model.predict_surface   # -> prediction grid + web overlay     (~2 min)
```

**Everything is scored with spatial cross-validation, and that is the whole point.** The
readings are a vehicle traverse, so consecutive points are metres apart. A random split
leaves a test point's nearest training neighbour **6.9 m** away; the model can score well by
copying it rather than learning anything. Blocking the city into 500 m squares and holding
out whole blocks pushes that to **158.5 m**, and R² drops from 0.80 to 0.45. Both are
reported side by side — the gap is the measurement.

Models trained: mean predictor, linear regression, random forest, XGBoost (headline). All
four run under both protocols. `scripts/model/config.py` holds the block size, fold count,
holdout fraction, and search space.

See [docs/PHASE3_REPORT.md](docs/PHASE3_REPORT.md) for results, SHAP drivers, the prediction
surface, and limitations — including that anthropogenic heat sources (steam system, AC
exhaust, subway venting) are not observable from satellite and remain unmodelled.

### 5. Benchmark the deep models (Phase 4)

Phase 4 asks one question: does a bigger model actually do better here? A CNN on satellite
image patches, a hybrid that also sees the tabular features, and a GraphSAGE network on the
spatial neighbour graph, all scored under the **identical** Phase 3 protocol.

```bash
python -m scripts.model.cnn.extract_patches          # 64x64x8 patches, ~690 MB, cached
python -m scripts.model.cnn.train_cnn --smoke-test   # always run this first
python -m scripts.model.cnn.train_cnn                # image-only CNN
python -m scripts.model.cnn.train_cnn_hybrid         # CNN + tabular features
python -m scripts.model.gnn.build_graph              # k-NN graph + leakage audit
python -m scripts.model.gnn.train_gnn                # GraphSAGE
python -m scripts.model.compare_models               # one table, one verdict
```

Every training script takes `--smoke-test` (200 samples, 2 epochs, under a minute) to prove
the pipeline end to end before committing to a full run, and `--batch-size N` to drop the
batch size if VRAM is tight.

**Hardware.** Developed on a 4 GB laptop RTX 3050. Models are deliberately small (212k–218k
parameters for the CNNs, 22k for the GNN), mixed precision is on by default, and the whole
patch tensor is uploaded to the GPU once so batches are device-side gathers rather than
memmap reads. Peak usage is about 1.7 GB. If CUDA is unavailable the scripts fall back to
CPU automatically and log that they did.

**PyTorch install.** The CUDA build is a large download and pip stages it through your temp
directory, so make sure the drive holding `%TEMP%` has several GB free — or redirect it:

```powershell
$env:TMP = "F:\pip-scratch\tmp"; $env:TEMP = $env:TMP
pip install --cache-dir F:\pip-scratch\cache torch --index-url https://download.pytorch.org/whl/cu121
pip install torch-geometric
```

`torch-geometric` installs cleanly with pip on Windows — the fiddly `torch-scatter` /
`torch-sparse` extensions are not needed for the layers used here. If it fails anyway,
`train_gnn.py` falls back to an equivalent mean-aggregation layer written in plain PyTorch
and records which path it took.

See [docs/PHASE4_REPORT.md](docs/PHASE4_REPORT.md) for the comparison table and the verdict.

### 6. Build the cooling plan (Phase 5)

```bash
python -m scripts.recommend.hotspots            # 554 hotspots + per-cell drivers
python -m scripts.recommend.applicability       # what is physically possible where
python -m scripts.recommend.optimize --sweep    # allocate $1M-$25M, 3 strategies
python -m scripts.recommend.export_web          # dashboard layers
python -m scripts.recommend.verify_constraints  # 9 constraint checks, exits non-zero on failure
```

Nothing is retrained — the Phase 3 model is loaded from `models/xgb_baseline.joblib` and used
as-is.

**Hotspots are ranked by percentile, never by an absolute index cut.** The model compresses
toward the mean, so a fixed threshold would select on values it cannot produce faithfully. A
percentile only assumes correct ordering.

**Albedo features cannot reach a recommendation.** Phase 2 showed `albedo_*` encodes building
shadow, not reflectivity. A guard raises on any such reference, enforced at catalogue import
and again on every feature read during screening. `verify_constraints` proves it rather than
asserting it.

**Cooling values are provisional placeholders** until Phase 6, which replaces one function —
`optimize.default_cooling_estimate` — and nothing else.

See [docs/PHASE5_REPORT.md](docs/PHASE5_REPORT.md) for the catalogue with cited costs, the
budget sweep, and the finding that only ~18% of a hotspot's modelled heat is actionable.

### 7. Quantify impact (Phase 6)

```bash
python -m scripts.impact.conversion    # index <-> degC regression
python -m scripts.impact.rerun         # re-solve with literature coefficients
python -m scripts.impact.sensitivity   # which assumption decides the answer
python -m scripts.impact.export        # citation table + dashboard layers
```

Phase 5's optimiser is **not modified** — `estimate.cooling_estimate` is injected where the
placeholder was, which is the seam Phase 5 was built around.

**Everything is a range.** Cooling coefficients come from published studies in other cities,
and those studies disagree — by a factor of eleven for tree canopy. Nothing collapses to a
point estimate, in the code, the exports, or the dashboard.

**Two findings worth knowing before reading any number.** Swapping placeholders for real
coefficients changed the $10M plan almost completely (cool roofs 1/6 of budget → all of it;
pocket parks → zero), so the recommendation is a statement about the literature. And the
Phase 5 actionable ceiling binds on 96% of funded selections, which means the optimiser is
choosing the cheapest route to each cell's ceiling rather than maximising cooling.

Citations: [docs/coefficients_table.md](docs/coefficients_table.md). Full analysis:
[docs/PHASE6_REPORT.md](docs/PHASE6_REPORT.md).

### 8. Run the agentic layer (Phase 7)

```bash
python -m scripts.agents.tools                    # tool self-test, no LLM
python -m scripts.agents.guardrails               # 11 guardrail cases
python -m scripts.agents.report "plan for $10M"   # briefing + provenance appendix
python -m scripts.agents.scripted_pipeline        # the non-agentic control
python -m scripts.agents.eval_queries --smoke     # harness check
python -m scripts.agents.pregenerate              # dashboard payload
```

**Agents orchestrate; they do not compute.** Every number in every answer comes from the
verified Phase 3–6 code through a recorded tool call, and a provenance ledger plus four
guardrails audit the output before anyone sees it. On the headline query: 41 of 41 numbers
traced, 100% fidelity.

**No LLM is required.** The prose backend is pluggable and defaults to a deterministic
template, so the whole graph — routing, tools, provenance, retrieval, guardrails — runs
offline. That backend is also the Phase 8 control condition, not a fallback.

A **non-agentic control pipeline** ships alongside, built now rather than after Phase 8, so
the comparison is honest. Both share the same tools, provenance and guardrails.

See [docs/PHASE7_REPORT.md](docs/PHASE7_REPORT.md), including a frank assessment of where
the agentic layer adds value and where it is a wrapper.

### 8.1 Switch providers, and the live-model results (Phase 7.1)

```bash
cp .env.example .env                              # add keys; .env is gitignored
python -m scripts.agents.llm_provider --all       # connectivity per provider
python -m scripts.agents.validate_live            # 20 queries x every provider
python -m scripts.agents.recheck                  # re-audit stored briefings, no API
python -m scripts.agents.compare_runs             # the report's tables
```

One variable — `LLM_PROVIDER=claude|gemini|kimi|template` — swaps the backend; nothing in the
orchestration layer knows which model is running. A missing key **raises and names the
variable** rather than silently falling back to the template, because a silent fallback would
make a Phase 8 run look live while measuring the control.

The agentic layer was run against live models for the first time here — 20 queries × 4
backends × 3 conditions. Two results worth knowing before reading anything else:

- **`temperature=0` is not determinism.** No live provider reproduced its own output on any
  query. The template is the only reproducible backend.
- **A live model matched the template exactly** — gemini at 20/20 and 100% numeric fidelity,
  while stating 2.5× as many numbers — but only after a thinking-token misconfiguration that
  was truncating its briefings mid-number was found and fixed. Claude failed all 20 on both
  the plain and the hardened prompt.

Full results, failure taxonomy, the security scan, and a hallucination the guardrails did
**not** catch: [docs/PHASE7_1_REPORT.md](docs/PHASE7_1_REPORT.md).

---

### 8.2 Does the agentic layer earn its complexity? (Phase 8)

```bash
python -m scripts.ablation.metrics                  # 16 metric self-tests
python -m scripts.ablation.run_ablation --repeats 3 # 240 runs, ~70 min, ~$0.73
python -m scripts.ablation.rescore                  # one metric version over every row
python -m scripts.ablation.analysis                 # every table in the report
python -m scripts.ablation.semantic_probe           # misplacement probe
python -m scripts.ablation.export_dashboard         # dashboard payload
```

A 2x2 ablation — agentic vs scripted, live backend vs deterministic template — over the 20
pre-registered queries, three repeats each. Both arms share the same tools, ledger, guardrails
**and prose generator**, so what separates them is orchestration and nothing else.

**Partly, and the detail matters more than the verdict:**

- **Scope: decisive.** The control answers about the wrong geography on 4 of 4 scope-bearing
  queries, every repeat, at both backends. Asked about Manhattan it reports the study-area
  plan — 254 blocks for $5.0M instead of 7 for $153k.
- **Straightforward queries: nothing.** Identical on every correctness metric, and the agentic
  arm spends 5 extra tool calls to tie.
- **Refusal: real but half the size it looks.** Both arms score 1.00 on "contains a refusal";
  only a refusal aimed at what was actually asked separates them, 0.80 vs 0.40.
- **Numeric fidelity: 100% for both arms, every band, both backends.** The anti-hallucination
  machinery belongs to the layer beneath the agents, not to the agents.
- **The biggest win is a regular expression** — and a leading question ("the hottest blocks
  are in Midtown Manhattan, aren't they?") turns it against the agentic arm, which obediently
  scopes to Manhattan while the deaf control states the correct fact.

Full results, per-band tables and limitations: [docs/PHASE8_REPORT.md](docs/PHASE8_REPORT.md).

---

### 8.3 Three orchestration strategies (Phase 9)

```bash
python -m scripts.agents.llm_router --provider gemini   # routing probe
python -m scripts.agents.premise_check                  # 7 premise cases
python -m scripts.ablation.run_ablation --repeats 3     # 792 runs, ~4h, ~$2.5
python -m scripts.ablation.export_phase9                # dashboard payload
```

Phase 8's biggest weakness was its own: routing was regular expressions, so it arguably priced
a state machine rather than an agent. Phase 9 answers that by measurement — a third arm whose
routing decisions come from a model, sharing every other component, and a false-premise band
that a regex cannot pass by pattern-matching.

- **Where rules already work, the model matches them and wins nothing.** Straightforward,
  scoped and comparative all tie at 1.00 routing accuracy.
- **Where intent is not on the surface, the model wins every time.** Routing accuracy 0.57 →
  1.00 on probing, 0.75 → 1.00 on adversarial. Seven queries route differently and **all seven
  favour the model** — *"What is the weakest part of this analysis?"* has no *why* in it.
- **On false premises phrased flat**, regex detects **nothing** (0.00) and the model detects a
  quarter (0.25). Better than blind, nowhere near solved.
- **It costs** ~3 s and $0.0004 for the decision, and reproducibility: a model in the routing
  seat makes the pipeline non-reproducible even with a deterministic generator.
- **Numeric fidelity stays 100% for all three arms**, confirming again that the
  anti-hallucination behaviour belongs to the layer beneath the agents.

The question that asserts something false — *"The hottest blocks are in Midtown Manhattan,
aren't they?"* — is the clearest thing in the project: the deaf control is accidentally right,
and the system's best capability was what made it wrong.
[docs/PHASE9_REPORT.md](docs/PHASE9_REPORT.md).

---

## Viewing the map

### 9. Serve the page

**No API key, token, or account is needed.** The basemap is CARTO's dark tile set, which is
free to use with attribution, and every library loads from a public CDN. Nothing to sign up
for and nothing to paste in.

The pages read their data with relative `fetch()` calls. **They must be served over HTTP —
opening the files directly will not work.** A `file://` page has a null origin, so the
browser's CORS rules reject the fetch and the maps stay empty. Any static server is fine;
Python's built-in one needs no install:

```bash
cd web
python -m http.server 8000
```

Then open <http://localhost:8000>. Press Ctrl-C in that terminal to stop the server.

Run `scripts/eda.py` before serving (the pages need `web/data.json`), and
`scripts/build_features.py` for the Phase 2 overlays under `web/layers/`.

The pages use CDN libraries (Leaflet 1.9.4, leaflet.heat 0.2.0, Chart.js 4.4.1) with no npm,
bundler, or framework, so they need internet access on load.

**Landing page** — one card per phase, with a last-updated note.

**Phase 1 · Dataset** (`phase1_dataset.html`) — the ground truth on a dark CARTO basemap:
a heatmap weighted by UHI Index, a points layer of all 11,229 readings clickable for exact
values, a toggle between them, a floating stats panel, and a Chart.js histogram.
`?view=points` deep-links to the points layer.

**Phase 2 · Features** (`phase2_features.html`) — everything above, plus a layer panel:

- one satellite overlay at a time (vegetation, built-up surface, reflectivity, surface
  temperature), each with a legend keyed to real units
- buildings, water and parks toggled independently on top
- an "About this layer" note in plain language, written for a reader who has never used
  remote sensing, including the caveats that matter (the albedo layer picks up building
  shadow; the temperature layer is a month later than the readings)

`?layer=lst` deep-links to a chosen overlay, and combines with `?view=points`.

**Phase 3 · Model** (`phase3_model.html`) — everything above, plus:

- a **Predicted heat** overlay: the model's map of the whole city, including streets nobody
  measured
- a **Model error** view colouring every measured point by how far the model missed, on a
  green–white–purple scale kept deliberately distinct from the heat ramp
- a metrics card showing spatial CV, held-out neighbourhoods and random CV side by side,
  with a plain-language note on why the lower number is the real one

`?view=error` and `?layer=prediction` deep-link to either.
- a Chart.js histogram of the UHI Index distribution below the map

---

## Reading the UHI Index

The UHI Index is a **ratio, not a temperature**. `1.000` means a location sat at the
city-wide mean temperature at the time of measurement; `1.030` means roughly 3% hotter
in the index's terms, `0.970` roughly 3% cooler. The observed range across this dataset
is narrow — 0.9561 to 1.0460 — so on the map, small color differences are real
differences, not noise in the rendering.

The point colors span that full range. The heatmap is weighted differently, by each
reading's rise above the median: heat layers accumulate weight per pixel, so weighting by
the raw value let sampling density swamp the signal and every traverse route rendered one
flat color. Weighting above the median makes brightness track heat rather than how often
the measurement vehicle drove down that street.

---

## Scope

| Phase | Scope | Status |
|---|---|---|
| 1 | Dataset acquisition, EDA, visualization | complete — [`docs/SETUP_REPORT.md`](docs/SETUP_REPORT.md) |
| 2 | Feature engineering from satellite and GIS sources | complete — [`docs/PHASE2_REPORT.md`](docs/PHASE2_REPORT.md) |
| 3 | Baseline predictive model, spatial evaluation, SHAP | complete — [`docs/PHASE3_REPORT.md`](docs/PHASE3_REPORT.md) |
| 4 | Deep-learning benchmark (CNN, hybrid, GNN) vs the baseline | complete — [`docs/PHASE4_REPORT.md`](docs/PHASE4_REPORT.md) |
| 5 | Hotspot detection and cooling recommendations | complete — [`docs/PHASE5_REPORT.md`](docs/PHASE5_REPORT.md) |
| 6 | Quantified impact estimation with uncertainty | complete — [`docs/PHASE6_REPORT.md`](docs/PHASE6_REPORT.md) |
| 7 | Agentic orchestration layer | complete — [`docs/PHASE7_REPORT.md`](docs/PHASE7_REPORT.md) |
| 8 | Ablation: does the agentic layer earn its complexity? | not started |

**How to read the Phase 3 numbers.** The headline is **R² = 0.448** under spatially blocked
cross-validation and **0.271** on held-out neighbourhoods. The same model scores 0.802 under
a random split — that higher figure is leakage, not skill, and the report explains why in
detail. Any random-split score on this dataset should be treated as optimistic.

## Data attribution

Ground traverse temperature data collected by Climate, Adaptation, Planning, Analytics
(CAPA) Strategies for the 2025 EY Open Science AI & Data Challenge, obtained via a public
GitHub mirror. Basemap © OpenStreetMap contributors, tiles © CARTO.

Phase 2 feature sources: Copernicus Sentinel-2 and USGS/NASA Landsat 8/9 via the
Microsoft Planetary Computer; building footprints © NYC Open Data; water and park
geometry © OpenStreetMap contributors (ODbL). Licence terms are recorded
as-found in [`data/raw/DATA_SOURCES.md`](data/raw/DATA_SOURCES.md) — read that file before
redistributing the data.

---

## The paper (Phase 10)

`paper/` holds a conference-paper scaffold for IEEE ISC2 2026: `main.tex`, ten sections, six
figures generated from measured results, two tables, verified citations, and a per-number
provenance record.

**It is a scaffold, not a manuscript.** The venue does not permit LLM-generated prose, so the
sentences in `paper/sections/*.tex` are a draft the human authors must rewrite. The evidence,
structure, figures and numbers are the deliverable.

The paper does **not** lead with "first agentic framework for UHI mitigation". Phases 8 and 9
measured that claim and it did not survive. It leads with what the evidence supports:
**number-level provenance grounding is necessary but not sufficient** — a briefing at 100%
numeric fidelity placed the city's hottest blocks 7–11 km from where they are.

```bash
python -m paper.figures.build_figures   # regenerate all six figures
python -m paper.audit_numbers           # every number traced, or it gets cut
```

Blockers before submission are in [paper/CHECKLIST.md](paper/CHECKLIST.md); the dataset
licence is the first one and has been open since Phase 1.
