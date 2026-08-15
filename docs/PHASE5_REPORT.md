# HeatAgent — Phase 5 Report: Hotspot Detection & Cooling Recommendations

**Scope:** find the blocks that most need cooling, work out what is physically possible in
each, and allocate a budget across them. First phase producing novel output rather than
predictions; the prediction half of the project is complete and frozen.

> **Headline.** 554 hotspots, **517 of them in the Bronx**. Targeted allocation buys up to
> **3.25× the cooling** of spreading the same money evenly. And the finding that constrains
> everything else: **only ~18% of what makes a hotspot hot is something a city can change.**

---

## 1. Hotspot detection

| | |
|---|---|
| Cells scored | 5,537 |
| Threshold | **90th percentile** (top 10%) |
| Hotspots | **554** |
| Predicted index range | 1.0109 – 1.0313 |
| Bronx | **517** (14.9% of its cells) |
| Manhattan | **37** (1.8% of its cells) |

### Why percentile, not an absolute threshold

The Phase 3 model compresses toward the mean: it predicts **0.9595–1.0313** where the truth
runs **0.9561–1.0460**. A rule like "flag every cell above 1.03" would therefore be selecting
on a value the model demonstrably cannot produce faithfully — it would catch a handful of
cells at the very top of the model's compressed range while missing genuinely hot blocks the
model under-called. Worse, it is unstable: retrain the model with different regularisation
and the compression changes, and the hotspot count silently moves with it.

A percentile assumes only that the model **orders** cells correctly. That is exactly what a
spatial-CV R² of 0.45 supports, and it is a much weaker claim than calibration. It also
keeps the hotspot count fixed at 10% across model versions, which matters once Phase 7 runs
this unattended.

The resulting cut lands at predicted index ≥ 1.0109. That number is an *output* of the
percentile, not a threshold anyone chose.

### The Bronx concentration

A Bronx cell is **8× more likely** to be a hotspot than a Manhattan cell (14.9% vs 1.8%).
This is consistent with Phase 3's SHAP: `building_height_mean_200m` was the single strongest
driver and pushed *cooler*, so Manhattan's tall canyons shade their own streets while the
low-rise Bronx bakes. Whatever else this project produces, the distributional result is the
one a city would act on first.

---

## 2. Intervention catalogue

| Intervention | Modifies | Unit | Cost / unit | Source |
|---|---|---|---|---|
| Street tree planting | `ndvi_mean_100m` | tree | **$3,300** | NYC Parks delivered cost, [Crain's New York](https://www.crainsnewyork.com/climate/it-costs-city-3300-plant-tree-heres-why) / [Forest for All NYC](https://forestforall.nyc/costs-city-plant-tree-why/) (2023) |
| Cool roof coating | `building_area_frac_200m` | 1,000 m² roof | **$26,900** | $0.50–$4.50/sq ft, [HomeGuide](https://homeguide.com/costs/roof-coating-or-sealing-cost) / [Angi](https://www.angi.com/articles/how-much-does-roof-coating-cost-square-foot.htm); midpoint $2.50 |
| Green roof | `ndvi_mean_100m`, `building_area_frac_200m` | 1,000 m² roof | **$215,000** | $10–$35/sq ft, [HomeGuide](https://homeguide.com/costs/green-roof-cost), consistent with US EPA extensive/intensive ranges; midpoint $20 |
| Reflective pavement | `ndbi_mean_100m` | 1,000 m² pavement | **$7,500** | $0.60–$0.80/sq ft applied (CoolSeal pilots), [Cronkite News](https://cronkitenews.azpbs.org/2020/07/28/phoenix-cool-pale-pavement-coating/) / [ASCE](https://www.asce.org/publications-and-news/civil-engineering-source/civil-engineering-magazine/article/2021/11/cool-pavements-help-relieve-urban-heat-islands) (2021) |
| Pocket park / lot conversion | `ndvi_mean_100m`, `ndbi_mean_100m` | 1,000 m² converted | **$250,000** ⚠️ | **ASSUMED** — see below |

**⚠️ The pocket-park cost is an assumption, not a citation.** Sourced figures exist for
minimal greening — Philadelphia's LandCare programme runs about
[$1.00/sq ft for initial clearing and seeding](https://shelterforce.org/2018/11/13/greening-vacant-lots-low-cost-big-effect-in-philly/),
and older APA guidance put vest-pocket parks near $3.50/sq ft including land — but neither
describes a built NYC park with drainage, paths, planting and land acquisition. Rather than
dress a guess as a citation, the entry carries `cost_is_assumed = True`, the dashboard legend
labels it *(cost assumed)*, and this is the single figure most in need of local validation.

The street-tree figure is the strongest in the table: it is NYC Parks' own delivered cost for
this exact city, not a national average, and it already includes sidewalk opening, topsoil
and two years of maintenance.

The catalogue is data, not logic — `scripts/recommend/interventions.py` holds a list of
dataclasses that screening and optimisation both read. Adding a sixth lever is an append.

---

## 3. Applicability screening

| Intervention | Viable hotspots | Median capacity |
|---|---|---|
| Street tree planting | 551 (99.5%) | 21.6 trees |
| Cool roof coating | 537 (96.9%) | 3.5 × 1,000 m² |
| Reflective pavement | 531 (95.8%) | 4.9 × 1,000 m² |
| Green roof | 499 (90.1%) | 3.5 × 1,000 m² |
| Pocket park | 475 (85.7%) | 1.0 × 1,000 m² |

**Only 1 hotspot of 554 has nothing viable at all.** Most common exclusions:

| Intervention | Dominant reason | Cells |
|---|---|---|
| Green roof | too little roof area | 47 |
| Pocket park | no available open land | 43 |
| Pocket park | already green — conversion adds little | 36 |
| Reflective pavement | surface not predominantly impervious | 23 |
| Cool roof | too little roof area to mobilise | 17 |
| Street trees | already well vegetated | 3 |

Rejections carry the offending value, not a generic flag: *"no available open land: 71% of
the area is building footprint"*.

---

## 4. Budget-constrained allocation

Three strategies over identical candidates (10,372 parcels = 554 cells × 5 interventions ×
4 capacity steps):

| Budget | Naive | Greedy | Optimised | Optimised vs naive |
|---|---|---|---|---|
| $1M | 0.0493 | 0.0607 | 0.0607 | **1.23×** |
| $5M | 0.1101 | 0.2644 | 0.2670 | **2.42×** |
| $10M | 0.1558 | 0.3794 | 0.4085 | **2.62×** |
| $25M | 0.2463 | 0.7138 | 0.8015 | **3.25×** |

> ### ⚠️ Cooling values are PROVISIONAL
> The coefficients behind every cooling number above are order-of-magnitude placeholders,
> **not literature values**. Phase 6 supplies the real ones. The *ratios between strategies*
> are meaningful — they depend on relative cost-effectiveness, which is dominated by the
> sourced cost figures. The *absolute* cooling numbers are not, and should not be quoted.
>
> Phase 6 replaces exactly one function — `optimize.default_cooling_estimate(intervention_id,
> units, cell) -> float` — and the optimiser, the three strategies, the comparison and every
> export are untouched.

**Targeting beats spreading, and the gap widens with budget.** At $1M nearly any plan is
capacity-limited and the strategies converge. By $25M the optimiser buys 3.25× the cooling of
treating every hot block identically. Greedy captures most of that on its own; the exact
solver adds a further 5–12% over greedy — real, but an order of magnitude smaller than the
gap to naive. **If a city takes one thing from this phase, it is "target" rather than "use an
exact solver".**

The $10M optimised plan spends on: reflective pavement (531 selections, $5.1M), pocket parks
(62, $3.4M), cool roofs (107, $1.6M). It buys no green roofs and no street trees at this
budget — both are expensive per unit of provisional cooling, and that ordering will change
when Phase 6 supplies real coefficients.

Curve: `docs/cost_benefit_curve.png`. Full numbers: `docs/optimiser_results.json`.

### A bug worth recording

The first knapsack used a 1-D rolling dynamic program. It was wrong — a rolling array cannot
support path reconstruction — and it produced solutions that **overspent the budget by up to
48%** while scoring *below* greedy. An exact method losing to a heuristic is the
contradiction that exposed it. It was replaced with a MILP (HiGHS via `scipy.optimize.milp`)
with an explicit budget constraint, one-parcel-per-pair constraints, and an assertion that
the returned solution is within budget. Optimised now dominates greedy at every budget, as it
must.

---

## 5. Constraint 2: no albedo in recommendation logic — verified, not asserted

Phase 2 established that `albedo_*` encodes building-shadow geometry rather than surface
reflectivity, and Phase 3's SHAP confirmed it. Deciding a cool-roof intervention from an
albedo feature would be deciding it from how tall the neighbours are.

Enforcement is structural, on two independent paths:

1. `assert_no_forbidden_features()` raises `ForbiddenFeatureError` on any `albedo*` name, and
   `interventions.py` runs it over its own catalogue **at import time**.
2. `applicability._read()` is the only route by which the screening module reads a feature
   value, and it re-checks every name. A future precondition naming an albedo column would
   fail loudly rather than silently work.

Cool roof and cool pavement are gated on **roof area, building count, NDBI and NDVI** — land
cover and built form, never apparent reflectivity.

`python -m scripts.recommend.verify_constraints` runs 9 checks and exits non-zero on
failure. All 9 pass: the guard raises on albedo and does *not* raise on legitimate features
(so it is not simply blocking everything), the shipped catalogue references no albedo
feature, albedo is classified `excluded` rather than `actionable`, the hotspot cut is a
percentile with no absolute threshold anywhere in config, every `expected_cooling()` still
returns `None`, and every feature an intervention claims to modify is an actionable one.

---

## 6. The actionable ceiling — a genuine research result

Per-hotspot SHAP attribution, split by whether a city can act on the feature:

| Role | Mean share of attribution |
|---|---|
| **Diagnostic** — cannot be changed | **74.6%** |
| **Actionable** — can be changed | **18.2%** |
| Excluded (albedo, shadow-confounded) | 7.1% |

**Roughly three quarters of what makes these blocks hot is fixed urban form.** Building
height, elevation, distance to water, distance to a main road — a city cannot move a hill or
relocate a river. The levers that exist (vegetation, built surface, roof treatment) address
under a fifth of the modelled signal.

This is not a caveat, it is the operating envelope. Three consequences:

1. **Every cooling estimate has a hard ceiling** well below "eliminate the hotspot". Any
   framing that implies a hot block can be made average is unsupported by this model.
2. **Recommendations must be framed conditionally** — *given this block's fixed form, here is
   the best achievable from what we control* — which is exactly how the dashboard popup
   presents it, separating "fixed characteristics" from "things we can change".
3. **Phase 6's impact estimates should be read against the 18%, not against 100%.** A lever
   that recovers a large share of the actionable fraction is a success even if the block
   stays in the top decile.

There is also a modelling caveat inside the finding: SHAP explains *the model*, not the city.
The 18% is the share of the model's explanatory power that sits in actionable features. If
the model under-uses vegetation — plausible, given Phase 3 found `lst_mean_100m_c` ranked
14th despite being the strongest single correlate — the true actionable share could be
higher. The direction of that bias is unknown.

---

## 7. Limitations

1. **Cost figures are US published estimates, not locally validated.** Only the street-tree
   figure is NYC-specific. Three are national midpoints of wide ranges (cool roof spans
   9× from $0.50 to $4.50/sq ft), and the pocket-park figure is an outright assumption.
   Costs drive the entire allocation, so the ranking of interventions is only as good as
   these numbers.
2. **Applicability rules are heuristic, not surveyed.** "Enough roof area" is inferred from
   `building_area_frac_200m`; structural capacity for a green roof is proxied by mean roof
   height, which is crude. No site survey, no ownership check, no permitting reality. A cell
   marked viable is *plausible*, not approved.
3. **Cooling values are provisional** until Phase 6 (§4).
4. **`building_area_frac_200m` is measured over a 200 m buffer but applied to a 100 m cell.**
   Roof and pavement areas are therefore neighbourhood-smoothed rather than block-exact.
5. **The borough split is a latitude line** (40.80°N), not a boundary polygon. Fine for
   reporting proportions; not a cadastral claim.
6. **Capacity assumptions are stated, not measured** — 40 plantable trees per fully-open
   cell, 15% of open ground convertible to park. Both are conservative guesses.
7. **Hotspots inherit every Phase 3 limitation**: single scene, single hour, LST 33 days
   offset, and R² of 0.27–0.45 on unseen neighbourhoods. The hotspot set is the model's
   opinion, not ground truth.

---

## 8. Scope

Phase 5 decides **what** and **where**. Not in this phase:

- **no quantified impact estimation** — Phase 6 supplies real cooling coefficients
- **no agentic orchestration** — Phase 7

## Reproducing

```bash
python -m scripts.recommend.hotspots            # -> hotspots.csv, hotspot_summary.json
python -m scripts.recommend.applicability       # -> applicability_matrix.csv
python -m scripts.recommend.optimize --sweep    # -> recommendations.csv, cost-benefit curve
python -m scripts.recommend.export_web          # -> web/layers/*.geojson
python -m scripts.recommend.verify_constraints  # -> 9 constraint checks, exit 0
```

Nothing is retrained. The Phase 3 model is loaded from `models/xgb_baseline.joblib` and used
as-is. Parameters live in `scripts/recommend/config.py`.
