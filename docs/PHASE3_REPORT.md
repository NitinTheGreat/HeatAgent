# HeatAgent — Phase 3 Report: Baseline Prediction Model

**Date:** 15 August 2026 · **Scope:** two new features, spatial cross-validation, baseline
models, SHAP attribution, and a full-AOI prediction surface.

> **Headline.** XGBoost reaches **R² = 0.448** under spatially blocked cross-validation and
> **R² = 0.271** on held-out neighbourhoods it never saw. The same model scores 0.802 under
> a random split, and Random Forest scores 0.941. Those higher numbers are artefacts of
> letting near-duplicate points straddle the split, and this report treats them as such.

---

## 1. Two new features

| Feature | Pearson r vs UHI Index | Rationale |
|---|---|---|
| `dist_to_major_road_m` | **−0.110** | Traffic waste heat and asphalt thermal mass. Nearer a major road, hotter. |
| `elevation_m` | **−0.282** | Cold air drains downhill and pools; exposure rises with height. |

Roads: OSM `highway` in motorway / trunk / primary / secondary plus `_link` variants —
13,594 ways, nearest-line distance in UTM 18N, median 21 m. Phase 2 only ever fetched
polygon layers, so a new Overpass query was needed; it is cached beside the existing water
and park extracts.

Elevation: Copernicus 30 m DEM (`cop-dem-glo-30`) via the Planetary Computer, two tiles
merged and clipped, spanning 0–91 m across the AOI. Open-Elevation remains a coded fallback
but was not needed.

Both signs came out as predicted, and both immediately earn their place — they rank **2nd
and 3rd** by SHAP importance (§5). The feature matrix is now 11,229 × 28.

---

## 2. Modelling data

| | |
|---|---|
| Input rows | 11,229 |
| Dropped for any NaN feature | **740 (6.59%)** |
| Rows modelled | **10,489** |
| Features used | 24 |
| Target spread | mean 1.000252, **std 0.016298**, range 0.9561–1.0460 |

NaNs are **dropped, not imputed**. They are not random: 712 of them are Sentinel-2 pixels a
cloud sat on, so they cluster in space. Imputing would invent optical measurements for
ground that was under cloud and carry those inventions into every score below. Imputation
can be revisited later, where it can be compared against this baseline rather than quietly
replacing it.

**Latitude and longitude are not model inputs.** They are kept alongside for splitting and
mapping only. A tree given coordinates on a dense traverse learns "this corner of the Bronx
reads 1.03" — which scores beautifully and generalises nowhere. The EY challenge rules
prohibit them for the same reason.

---

## 3. Spatial cross-validation, and why random splitting is wrong here

The 11,229 readings are a vehicle traverse: consecutive points are metres apart and were
recorded seconds apart. Under a random split, a point lands in training and the point three
metres away lands in test. The model does not have to learn anything about heat to score
well on that — it only has to interpolate between near-identical rows it has already seen.

**This is measured, not asserted.** Median distance from a test point to its nearest
training point:

| Protocol | Median nearest training point |
|---|---|
| Random 5-fold | **6.9 m** |
| Spatially blocked 5-fold | **158.5 m** |

Design: the AOI is cut into **500 m** square blocks in UTM 18N — 165 blocks, median 62
points each (range 2–188). Whole blocks are assigned to folds via `GroupKFold`, so a fold's
test points are never within one block of its training points. Block size is a config
constant (`SPATIAL_BLOCK_SIZE_M`).

A separate **19.9% of blocks (2,092 points)** is drawn in contiguous runs and reserved as a
final holdout. It is not touched during tuning or model selection, and is scored exactly
once. Contiguous runs rather than scattered blocks make it a harder and more realistic
test: whole unseen neighbourhoods, not isolated blocks ringed by training data.

---

## 4. Results

RMSE and MAE are also given as a percentage of the target standard deviation (0.016298).
This matters more than usual here: the UHI Index varies by ±0.016 across the entire city,
so an RMSE of 0.012 is not "small" — it is roughly three quarters of the signal. **Read R²
first.**

| Model | Protocol | RMSE | % of std | MAE | % of std | R² |
|---|---|---|---|---|---|---|
| Mean predictor | random | 0.016298 | 100.0% | 0.013194 | 81.0% | −0.000 |
| Mean predictor | spatial | 0.016383 | 100.5% | 0.013239 | 81.2% | −0.011 |
| Linear regression | random | 0.013355 | 81.9% | 0.010657 | 65.4% | 0.329 |
| Linear regression | spatial | 0.014323 | 87.9% | 0.011404 | 70.0% | **0.228** |
| Random forest | random | 0.003946 | 24.2% | 0.002780 | 17.1% | 0.941 |
| Random forest | spatial | 0.012560 | 77.1% | 0.009868 | 60.6% | **0.406** |
| **XGBoost** | random | 0.007259 | 44.5% | 0.005683 | 34.9% | 0.802 |
| **XGBoost** | **spatial** | **0.012111** | **74.3%** | **0.009636** | **59.1%** | **0.448** |
| **XGBoost** | **held-out neighbourhoods** | **0.012975** | **79.6%** | **0.010515** | **64.5%** | **0.271** |

Tuning: 25-candidate randomised search inside spatially blocked folds, on the training
portion only. Selected `max_depth=3, learning_rate=0.03, n_estimators=900, subsample=0.7,
colsample_bytree=0.7, min_child_weight=1, reg_lambda=5.0` — a shallow, heavily regularised
model, which is the right shape for 8k rows and a narrow target.

### The random-versus-spatial gap

| Model | Random R² | Spatial R² | Optimism |
|---|---|---|---|
| Linear regression | 0.329 | 0.228 | 0.101 |
| Random forest | 0.941 | 0.406 | **0.535** |
| XGBoost | 0.802 | 0.448 | **0.354** |

Random Forest is the clearest illustration in the whole project. At R² = 0.941 under random
splitting it looks like a solved problem. It is not solving anything — it is memorising
neighbours seven metres away. The flexible models are punished hardest by honest
evaluation, because flexibility is exactly what lets a model exploit leakage; the linear
model, which cannot memorise, loses only 0.10.

**What this implies for any prior random-split result on this dataset** — including
published scores on the EY challenge — is that it is not comparable to these numbers and
is likely optimistic by a wide margin. A reported R² above 0.9 on a dense traverse should
be assumed to be measuring point density unless the evaluation is explicitly spatial.

The holdout (0.271) sits below spatial CV (0.448) because it is whole contiguous
neighbourhoods rather than blocks surrounded by training data. It is the most pessimistic
number here and the most honest.

---

## 5. What the model uses (SHAP)

Top drivers by mean |SHAP|, share of total attribution:

| # | Feature | Share | Effect |
|---|---|---|---|
| 1 | `building_height_mean_200m` | 19.5% | taller → cooler |
| 2 | `elevation_m` | 10.6% | higher → cooler |
| 3 | `dist_to_major_road_m` | 10.1% | further → cooler |
| 4 | `building_height_max_200m` | 7.6% | mixed |
| 5 | `building_area_frac_200m` | 5.2% | denser → hotter |
| 6 | `ndbi_mean_100m` | 5.0% | more built → hotter |
| 7 | `building_count_200m` | 4.9% | more → cooler |
| 8 | `dist_to_water_m` | 4.5% | further → hotter |
| 9 | `dist_to_park_m` | 4.4% | further → hotter |
| 10 | `ndvi_mean_100m` | 4.0% | greener → cooler |

Plots: `docs/shap_summary.png`, `docs/shap_importance.png`. Machine-readable ranking for
Phase 5: `docs/feature_importance.json`, which also flags which features an intervention
can actually move — telling a city to relocate a neighbourhood further from a river is not
a recommendation.

Every physical sign is sensible. Urban form dominates: building height, elevation and road
proximity together account for 40% of attribution.

**Two findings worth carrying forward.**

*Land surface temperature underperforms its correlation.* `lst_mean_100m_c` is the
strongest single correlate at **+0.41**, yet ranks **14th** at 2.9% of attribution. Its
univariate signal is largely absorbed by urban form once building height, elevation and
road distance are present, and the +33-day scene offset limits what it can add beyond that.
It is not useless, but it is not the workhorse the correlation table implies.

*Single-pixel features are noise.* All four `_point` features rank **21st–24th**, each under
0.4%, while their 100 m buffer means rank high. This is the Phase 2 attenuation finding
appearing again: one 10 m pixel is mostly texture, and averaging is what turns it into
signal.

### How the albedo columns behaved

Phase 2 established that these encode building shadow, not surface reflectivity. Under
SHAP they rank **12th (`albedo_mean_100m`, 3.5%), 13th (`albedo_std_100m`, 3.3%) and 24th
(`albedo_point`, 0.2%)** — present but not load-bearing, and `albedo_mean_100m` retains its
positive direction (higher apparent albedo → hotter), which is the shadow artefact, not
physics. `feature_importance.json` marks all three `shadow_confounded: true` so Phase 5
cannot mistake them for a reflectivity lever and recommend repainting roofs on the strength
of a shadow signal.

---

## 6. Full-AOI prediction surface

The traverse covers a few hundred kilometres of street; the satellite features exist
everywhere, so the model can be asked about every block in between. That is the point of
building it.

| | |
|---|---|
| Grid resolution | **100 m** |
| Candidate cells | 7,324 |
| Dropped — incomplete features (cloud, no coverage) | 1,240 |
| Dropped — open water | 1,215 |
| **Cells predicted** | **5,537** |
| Predicted range | 0.9595 – 1.0313 |
| Training target range | 0.9561 – 1.0460 |

Outputs: `data/processed/prediction_grid.csv` and `web/layers/prediction_surface.png`.

The grid is clipped to the convex hull of the training points buffered by 500 m. Beyond
that the model would be extrapolating into ground it has no evidence about — New Jersey
sits inside the AOI bounding box and no reading was ever taken there. Features for grid
cells are computed by **the same Phase 2 modules** that built the training features;
reimplementing them would let the two drift apart and the predictions would quietly stop
meaning the same thing.

Note the predicted range is **narrower than the truth**. A regularised regressor pulls
toward the mean, so the hottest real blocks are hotter than this surface shows. Anything
downstream that thresholds on predicted values needs to account for that compression.

---

## 7. Limitations

1. **Anthropogenic heat is largely unmodelled.** NYC's district steam system, air
   conditioning condensers rejecting indoor heat onto the street, subway grate venting and
   building exhaust are invisible to optical and thermal satellite imagery.
   `dist_to_major_road_m` is a partial proxy for the traffic component only. This is a
   stated residual, not something the current feature set can close, and it is a plausible
   contributor to the unexplained variance.
2. **LST is 33 days after the traverse.** Every Landsat 8/9 overpass inside the target
   window was 76–100% clouded over the AOI (Phase 2, §6). The scene used describes the
   spatial pattern of surface heat, not conditions on the afternoon of the readings.
3. **Single scene, single hour.** Every satellite feature comes from one overpass, and the
   ground truth is one hour of one summer afternoon. Nothing here supports seasonal,
   diurnal, or other-weather generalisation.
4. **Albedo is shadow-confounded** (Phase 2 finding, §5 above).
5. **6.59% of readings are excluded** by the drop-NaN rule, and they are spatially
   clustered under cloud rather than scattered at random.
6. **R² = 0.27–0.45 leaves most of the variance unexplained.** The model beats the mean
   predictor decisively and is useful for ranking which blocks run hot, but it should not
   be read as an accurate per-street thermometer.

---

## 8. Scope

Phase 3 delivers features, a trained baseline, honest evaluation, interpretability, and a
prediction surface. Not in this phase:

- **no cooling-intervention recommendations** — Phase 5
- **no impact or cost estimation** — Phase 6
- **no agent logic, planning, or tool use** — Phase 7

## Reproducing

```bash
python scripts/build_features.py                  # adds the two new features
python -m scripts.model.prepare_data              # -> data/processed/model_data.csv
python -m scripts.model.train_baseline            # -> models/, docs/model_results.json
python -m scripts.model.explain                   # -> SHAP plots + feature_importance.json
python -m scripts.model.predict_surface           # -> prediction grid + raster overlay
```

Every parameter lives in `scripts/model/config.py`. Full numbers:
`docs/model_results.json`.
