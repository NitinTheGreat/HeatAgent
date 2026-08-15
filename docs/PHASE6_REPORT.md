# HeatAgent — Phase 6 Report: Quantified Impact Estimation

**Scope:** replace Phase 5's provisional placeholders with literature-derived coefficients,
carry uncertainty through every calculation, and test which assumption actually decides the
answer.

> ### Framing — read this before any number below
> These are **literature-derived estimates transferred from published studies in other
> cities**, not measurements from this study area. **No intervention here has been deployed
> or validated.** This system **prioritises where intervention is most cost-effective; it
> does not predict realised cooling outcomes.** Every figure is reported as a range. A single
> number from this phase, quoted without its range, is a misquotation.

> ### Headline
> Two findings dominate. **The allocation changed almost completely** when real coefficients
> replaced placeholders — cool roofs went from a sixth of the $10M budget to all of it,
> pocket parks vanished. And **the actionable ceiling, not the coefficients, is what limits
> the result**: it binds on 96% of funded selections, to the point where all-low and
> all-central coefficients produce an identical total.

---

## 1. Coefficient library

| Intervention | Low | Central | High | Units | Quantity | Time of day |
|---|---|---|---|---|---|---|
| Tree canopy | 0.07 | **0.30** | 0.80 | °C per +10% canopy | air temp | afternoon / daily |
| Cool roof | 0.30 | **0.61** | 0.90 | °C per +0.1 albedo | air temp | afternoon / avg / peak |
| Green roof | 0.00 | **0.10** | 0.35 | °C per +0.1 roof greened | air temp, pedestrian | daytime |
| Reflective pavement | 0.08 | **0.15** | 0.50 | °C per +0.1 albedo | air temp | afternoon |
| Pocket park | 0.00 | **0.30** | 1.00 | °C per 1,000 m² converted | air temp (inferred) | daytime |

Full citations, contexts and caveats: **`docs/coefficients_table.md`**.

### One anchor from the brief did not check out

The brief cited Santamouris (Solar Energy 103, 2014) for a **peak ambient reduction of
0.57–2.3 K per 0.1 albedo**. That paper reports **0.3 K for *average* ambient temperature**
and **0.9 K for *peak***. Repeated searches did not locate a 0.57–2.3 K range in that source.
It is **not used anywhere**; the verified 0.3 and 0.9 became the cool-roof low and high
bounds. Recorded in `coefficients.UNVERIFIED_ANCHORS` so the finding lives in the code.

The other three anchors did check out: WRI's ~0.3 °C per 10% canopy, the npj Urban
Sustainability 2025 figures (0.8 °C per 10%, 1.5 °C per 30% in heat-prone areas), and the
Boston −0.61 °C per 0.1 albedo.

### The tree coefficient spans a factor of 11

The best-matched source in the entire library — [Smith et al. 2025, *Communications Earth &
Environment*](https://www.nature.com/articles/s43247-025-02462-3), northeastern US,
afternoon, air temperature, real city — gives tree canopy **−0.07 °C per 10%**. The npj
heat-prone figure is **−0.8 °C**. That is an eleven-fold disagreement between credible
sources on the single most popular urban cooling intervention, and it is the widest spread
here. Taking 0.30 as central rather than Boston's 0.07 is a deliberate and arguably generous
choice; the entry says so.

### Two coefficients carry substantive warnings

**Reflective pavement raises mean radiant temperature by 5–7 °C at midday** even while
lowering air temperature, because it reflects shortwave radiation onto people standing on
it. This model optimises air temperature and **cannot see that penalty**. Any pavement
deployment must weigh it separately.

**Green roofs are credited only with street-level air cooling**, which is small and
contested — [Brousse et al. 2024](https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2024GL109634)
find roughly 0 °C city-wide in London while a 43-megacity study finds them better than cool
roofs at pedestrian level. Their real benefits (roof surface, building energy, stormwater)
are outside this model's target and are not counted. That is correct for this model and
understates the intervention's overall value.

---

## 2. UHI Index ↔ °C conversion

Derived by OLS of `lst_mean_100m_c` on `UHI Index` over the 10,489 modelled points:

| | |
|---|---|
| Slope | **66.65 °C per index unit** |
| 95% CI | 63.88 – 69.42 (±4.2%) |
| R² | **0.175** |
| n | 10,489 |
| One target σ (0.0163) | **1.09 °C** (1.04 – 1.13) |

### The approximation, and its direction

**These are different physical quantities.** The UHI Index is near-surface **air**
temperature from a ground traverse on 2021-07-24, 15:00–16:00. LST is **surface** temperature
from a satellite pass **33 days later**. Surface temperature swings far more than air
temperature over the same ground — a black roof sits tens of degrees above the air above it,
while city air varies by a few degrees. A slope fitted against LST therefore **overstates °C
of air temperature per index unit**. The direction of the bias is known; its magnitude is not.

**The narrow CI is misleading if read as total uncertainty.** ±4.2% is sampling error on the
slope with n = 10,489. It says nothing about the structural surface-vs-air mismatch, which
is the dominant term and is not quantifiable from this data. The R² of 0.175 is the visible
symptom: the index explains 18% of LST variance, which is what two different quantities
measured a month apart should look like.

**Index units are what this project actually models. °C is an interpretable gloss with a
documented upward bias.** Both are reported everywhere.

---

## 3. Impact estimates

All figures **low – central – high**, summed across treated cells. Summed °C across cells is
a **prioritisation score, not a city-wide temperature drop**.

| Budget | Strategy | Cells | Cooling (°C) | Cooling (index) |
|---|---|---|---|---|
| $1M | spread evenly | 553 | 1 – 6 – 16 | 0.02 – 0.09 – 0.24 |
| $1M | optimised | 61 | 7 – 14 – 21 | 0.11 – 0.21 – 0.32 |
| $5M | spread evenly | 553 | 7 – 28 – 74 | 0.10 – 0.42 – 1.12 |
| $5M | optimised | 254 | 26 – 53 – 79 | 0.38 – 0.80 – 1.19 |
| **$10M** | spread evenly | 553 | 12 – 50 – 132 | 0.17 – 0.74 – 1.99 |
| **$10M** | **optimised** | **459** | **43 – 87 – 129** | **0.65 – 1.31 – 1.94** |
| $25M | spread evenly | 553 | 20 – 86 – 228 | 0.29 – 1.28 – 3.44 |
| $25M | optimised | 552 | 43 – 100 – 208 | 0.65 – 1.50 – 3.14 |

Curve with uncertainty bands: `docs/cost_benefit_curve_real.png`.

### The bands overlap between strategies — and at $25M the ordering inverts

At $10M the optimised plan spans 43–129 °C and spreading evenly spans 12–132 °C. **Under the
optimistic coefficients, spreading evenly matches or beats optimising** (132 vs 129 at $10M;
228 vs 208 at $25M). The reason is structural: the naive plan buys street trees across all
553 cells, and the tree coefficient has the widest range in the library, so its high end runs
away. Optimising wins clearly on central and cautious coefficients and loses on optimistic
ones.

**The honest statement is therefore: targeting beats spreading under most, not all, of the
credible coefficient space.** Phase 5's provisional run claimed a clean 2.6–3.25× advantage;
with real coefficients and honest bands, it is 1.7–1.9× at central values and not guaranteed
at the optimistic end.

---

## 4. Before / after — the allocation changed almost completely

$10M optimised plan, Phase 5 provisional vs Phase 6 real:

| Intervention | Provisional picks | Provisional spend | Real picks | Real spend |
|---|---|---|---|---|
| Cool roof coating | 107 | $1.6M | **459** | **$10.0M** |
| Reflective pavement | 531 | $5.1M | **3** | **$0.04M** |
| Pocket park | 62 | $3.4M | **0** | **$0** |

**Almost nothing survives contact with the real coefficients.** Pocket parks disappear
entirely, pavement is reduced to a rounding error, and cool roofs go from a sixth of the
budget to all of it.

This is the most important methodological result in the phase: **the plan a city would fund
is decided by the coefficient library, not by the optimiser.** Phase 5 anticipated a
reordering; the magnitude is larger than expected. Any published recommendation from a system
like this is a statement about the literature it was fed, and should be read that way.

---

## 5. Sensitivity — what actually decides the answer

$10M, optimised, one assumption varied at a time. Base case 87.5 °C.

| Scenario | Cooling (°C) | Change | Dominant intervention |
|---|---|---|---|
| **Pocket-park cost → low** | 158.6 | **+81%** | cool roof |
| **Cool-roof cost → low** | 138.9 | **+59%** | **reflective pavement** ⚠ |
| Cool-roof cost → high | 61.1 | −30% | cool roof |
| **All coefficients → high** | 66.2 | −24% | **reflective pavement** ⚠ |
| Street-tree cost → low | 108.9 | +24% | cool roof |
| All coefficients → low | 87.5 | **±0%** | cool roof |
| Green-roof cost (either end) | 87.5 | ±0% | cool roof |

Tornado plot: `docs/sensitivity.png`.

### Cost assumptions matter more than cooling coefficients

The top three movers are all **costs**, not coefficients. The single most influential
assumption is the **pocket-park cost** (+81%) — which Phase 5 had already flagged as its one
outright non-sourced figure. **Two independent lines of reasoning landing on the same number
is a useful convergence: that is the figure most worth measuring locally.**

### The dominant intervention is NOT stable

Cool roofs dominate 11 of 13 scenarios, but **reflective pavement takes over** under
all-high coefficients and under a low cool-roof cost. Reported as instability rather than
smoothed over. The plan is robust to *some* assumption changes and not to others, and a
funder should know which.

---

## 6. The actionable ceiling dominates everything

**This is the finding that reframes the phase.**

| | |
|---|---|
| Ceiling bind rate, all estimate calls | **46.9%** of 23,928 |
| Selections funded at $10M that are capped | **96.3%** (445 of 462) |
| Cap rate: low / central / high coefficients | 21% / 58% / 89% |

Phase 5 found only ~18.2% of a hotspot's SHAP attribution sits in features a city can change.
Enforcing that as a per-cell cap turns out to bind on nearly everything that gets funded.

The consequence: **the optimiser is no longer selecting on cooling magnitude. It is
selecting the cheapest way to reach each cell's ceiling.** The visible symptom is that
all-low and all-central coefficients produce an *identical* 87.54 °C — both exceed the cap,
both get clipped to the same place. It also explains §5: costs dominate the sensitivity
ranking precisely because the ceiling truncates the coefficients.

Practical reading: **beyond a fairly modest budget, more optimistic cooling science does not
buy more cooling in this framework.** What buys more is cheaper delivery, or interventions
that move the 82% currently classified as fixed urban form — which none of the five in the
catalogue do.

### A known imprecision, disclosed

The ceiling is applied per (cell, intervention) because that is the optimiser's call
signature. A cell receiving two interventions could therefore slightly exceed its own
ceiling. This affected **3 of 459 cells at $10M, 0.22% of the plan total**. City-wide figures
in `impact_estimates.csv` and on the dashboard are clipped per cell; the raw per-selection
estimates are not.

---

## 7. Constraint check

`python -m scripts.recommend.verify_constraints` → **all 9 checks pass, exit 0**, unchanged
after this phase. Percentile-based hotspot ranking, no albedo feature reachable by
recommendation logic, and every feature an intervention modifies still classified actionable.

Phase 5's design seam held exactly as intended: `estimate.cooling_estimate` was injected
where `optimize.default_cooling_estimate` was, and the optimiser, the three strategies, the
candidate builder and the exports were **not modified**.

---

## 8. Limitations

1. **No field validation.** Nothing in this study area has been deployed or measured. Every
   cooling figure is transferred from elsewhere.
2. **Coefficients come from other cities and climates.** Only the Boston cool-roof value is
   both northeastern-US and afternoon-measured. Pavement coefficients come from hot-arid
   Phoenix and Los Angeles; park figures include tropical cities.
3. **The °C conversion approximates air temperature from surface temperature**, with a known
   upward bias of unquantified size (§2).
4. **The diminishing-returns form is assumed, not measured.** `(1−e^{−kf})/(1−e^{−k})` with
   k = 2 is a judgement about curvature. Nothing was fitted.
5. **Physical translations are assumptions**: 30 m² of mature crown per street tree, +0.40
   albedo for a roof coating, +0.15 for pavement sealant.
6. **The pocket-park size threshold is not met.** The literature documents cooling for parks
   above ~2 ha; a deployment unit here is 0.1 ha, twenty times smaller. Its cost is also
   assumed. Pocket-park estimates are the weakest numbers this project produces.
7. **Summed °C across cells is a prioritisation score**, not a predicted city-wide
   temperature drop. Adding per-cell cooling values is not physically meaningful as a total.
8. **Everything inherited from earlier phases still applies**: single satellite scene, single
   hour of ground truth, LST 33 days offset, spatial-CV R² of 0.27–0.45.

---

## 9. For the paper

> HeatAgent identifies where cooling intervention is most cost-effective across 554 predicted
> heat hotspots, using intervention-effect coefficients transferred from published studies in
> other cities. It reports estimated cooling as ranges reflecting the disagreement among
> those sources, and enforces a ceiling derived from the share of modelled heat attributable
> to features a city can modify. **The system is a prioritisation tool. It does not predict
> the cooling that would be realised by deployment, and no intervention in this study has
> been implemented or validated.** Its allocations are demonstrably sensitive to the
> coefficient library and to cost assumptions, both of which are reported and tested rather
> than held fixed.

## 10. Scope

Phase 6 quantifies impact with uncertainty. **Agentic orchestration is Phase 7.**

## Reproducing

```bash
python -m scripts.impact.conversion      # -> index<->degC regression
python -m scripts.impact.rerun           # -> impact_estimates.csv, real cost-benefit curve
python -m scripts.impact.sensitivity     # -> sensitivity.png, scenario table
python -m scripts.impact.export          # -> coefficients_table.md, dashboard layers
python -m scripts.recommend.verify_constraints   # -> 9 checks, exit 0
```

Nothing is retrained and the Phase 5 optimiser is unmodified. Parameters live in
`scripts/impact/config.py`; coefficients and their citations in
`scripts/impact/coefficients.py`.
