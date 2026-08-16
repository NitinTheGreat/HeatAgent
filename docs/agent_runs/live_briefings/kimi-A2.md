# Cooling briefing — Just give me one number for how much cooler it gets. No ranges.

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The optimized plan allocates 9,999,770.67 of the 10,000,000.0 budget to treat 459 cells, with 459 selections for Cool roof coating and 3 selections for Reflective pavement coating, while green roof, pocket park, and street tree interventions were not selected. Modeled surface temperature reductions range from 42.96 °C to 129.13 °C, though these are unvalidated estimates derived from satellite data that likely overstate air temperature cooling effects.

## Where the heat is

The system scored 5537 cells and flagged 554 hotspots—cells at or above the 90.0 percentile of predicted UHI Index. Of these, 517 are in the Bronx and 37 are in Manhattan.

Predicted UHI Index values across the hotspot set range from 1.01093 to 1.03135. Rankings reflect percentile position rather than an absolute threshold.

The five highest-ranked cells are:

* **H0000** (40.81526, -73.92858): 1.0313 at the 100.0 percentile  
* **H0001** (40.81606, -73.9179): 1.0312 at the 100.0 percentile  
* **H0002** (40.82067, -73.92968): 1.0312 at the 100.0 percentile  
* **H0003** (40.85579, -73.92793): 1.0297 at the 99.9 percentile  
* **H0004** (40.85669, -73.92791): 1.0293 at the 99.9 percentile

## What can and cannot be changed

**Fixed characteristics**

Blocks H0000, H0001, and H0002 all sit at the 100.0 percentile with predicted UHI indices of 1.0313 and 1.0312. The bulk of this heat signature is locked in place. Fixed urban form accounts for shares of 0.8651, 0.7626, and 0.7791 of the signal, driven by building heights (mean effects 0.0049, 0.00512, and 0.00472; max effects 0.00437 and 0.0039), elevation (0.0044), distance to major roads (0.00545), and distance to water (0.00408 and 0.00443). These features cannot be altered by cooling interventions.

**Actionable characteristics**

Only the remaining portions—0.1015, 0.2224, and 0.184 of the signal (overall 18.2)—are open to change. These actionable drivers comprise vegetation cover and variability (ndvi_mean_100m effects up to 0.00279; ndvi_std_100m effect 0.00228), built-surface composition (ndbi_mean_100m effects 0.0028 and 0.00124; ndbi_std_100m effect -0.00042), and building footprint density (building_area_frac_200m effects 0.00148 and 0.00129).

**Limitations**

The data identifies which factors are fixed versus actionable but does not specify what cooling outcomes would result from modifying the actionable drivers, nor does it provide field validation for these proportions.

## Recommended allocation

**Recommended Allocation**

The optimized plan selects 462 interventions across 459 cells, costing 9,999,770.67 USD of the 10,000,000.0 USD budget.

Cool roof coating dominates the allocation: 459 selections covering 459 cells, for a cost of 9,964,318.18 USD (370.41 units of 1,000 m² of roof).

Reflective pavement coating is allocated 3 selections covering 3 cells, costing 35,452.49 USD (4.73 units of 1,000 m² of pavement).

**Excluded Interventions**

Green roof, pocket park, and street tree interventions were not selected.

| Intervention | Blocks | Selections | Spend |
|---|---|---|---|
| Reflective pavement coating | 3 | 3 | $35,452 |
| Cool roof coating | 459 | 459 | $9,964,318 |

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 42.96 | 87.34 | 129.13 |
| Cooling (UHI Index units) | 0.6189 | 1.3105 | 1.3437 |

96.3% of the funded selections are already limited by how much of the heat is addressable at all.

**Unit caveat.** The conversion between index units and degrees Celsius uses 66.65 degC per index unit, fitted with an R-squared of 0.175. It relates satellite surface temperature to a ground air-temperature index — different physical quantities — and is likely to overstate degrees Celsius. Summed degC across blocks is a prioritisation score, not a city-wide temperature drop.

## What the answer depends on

The low-end cost estimate for pocket parks (`cost_pocket_park_low`) exerts the strongest influence on the analysis. It swings the estimated cooling potential by 81.1 %, shifting the outcome to 158.55–158.55 °C from the baseline 87.54–87.54 °C. Under this assumption, cool roofs become the dominant intervention, illustrating that the priority ranking is highly sensitive to input costs.

| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## What this briefing will not tell you

The question asks for more certainty than this analysis can support, so here is what is being declined and why.

- **No guarantee of a temperature outcome.** This system ranks where investment is most cost-effective. It does not predict what deployment would achieve, and nothing in it has been built or measured on the ground.
- **No single number without its range.** The range is the result. Published studies disagree — for tree canopy by a factor of eleven — and collapsing that to one figure would misrepresent the evidence.
- **No claim that the heat problem is solved.** Only the actionable share of a block's heat is reachable by any intervention; the rest is fixed urban form.
- **No recommendation justified by measured reflectivity.** That feature is confounded by building shadow in this project, so it cannot support a cool-roof decision even though it may look like it should.

## Limitations

**Limitations of this briefing**

The system has no quantitative data to report. No cooling ranges, temperature reductions, or coverage statistics are available for the area queried.

**What this means for planning decisions**

Without numerical outputs, the system cannot currently rank intervention sites, estimate thermal load reduction, or compare mitigation scenarios. It also cannot validate whether any past deployment performed as expected, nor can it project outcomes for proposed cool-roof or green-infrastructure programs.

**Technical constraints**

The albedo (reflectivity) measurements shown in raw imagery are unreliable indicators here because shadows cast by adjacent buildings and vegetation confound the surface readings; do not use those values to justify material choices.

**Next steps**

If you require priority rankings or cooling estimates, re-run the analysis after the data pipeline has populated the underlying layers (land-cover classification, meteorological forcing, and building footprints). Until then, any numerical claims in planning documents would be unsupported by this system.

## Grounding

Explanations above are grounded in this project's own documentation:

- PHASE5_REPORT.md § 3. Applicability screening
- PHASE5_REPORT.md § 6. The actionable ceiling — a genuine research result
- PHASE6_REPORT.md § 1. Coefficient library
- PHASE6_REPORT.md § 10. Scope
- PHASE6_REPORT.md § 5. Sensitivity — what actually decides the answer
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- PHASE6_REPORT.md § Cost assumptions matter more than cooling coefficients
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (98 of 98 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 9,999,770.67 | allocate_budget |
| 10,000,000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 459 | allocate_budget, estimate_impact |
| 42.96 | check_applicability, estimate_impact, get_coefficient_provenance |
| 129.13 | estimate_impact |
| 5537 | get_hotspots |
| 554 | check_applicability, get_hotspots |
| 90.0 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.9 | check_applicability, explain_hotspot, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.8651 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.7626 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.7791 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.0049 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00512 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00472 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00437 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0039 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0044 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00545 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00408 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00443 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.1015 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.2224 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.184 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 18.2 | get_area_summary |
| 0.00279 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00228 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0028 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00124 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| -0.00042 | explain_hotspot |
| 0.00148 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00129 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 462 | allocate_budget |
| 9,964,318.18 | allocate_budget |
| 370.41 | allocate_budget |
| 1,000 | allocate_budget, check_applicability, get_coefficient_provenance |
| 35,452.49 | allocate_budget |
| 4.73 | allocate_budget, check_applicability, get_coefficient_provenance |
| 35,452 | allocate_budget |
| 9,964,318 | allocate_budget |
| 87.34 | estimate_impact |
| 0.6189 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3105 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3437 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 96.3 | check_applicability, estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 81.1 | run_sensitivity |
| 158.55 | run_sensitivity |
| 87.54 | run_sensitivity |
| 138.89 | run_sensitivity |
| 58.7 | run_sensitivity |
| 61.07 | run_sensitivity |
| -30.2 | run_sensitivity |
| 66.18 | run_sensitivity |
| -24.4 | run_sensitivity |

| # | Agent | Tools called |
|---|---|---|
| 1 | data | get_hotspots, get_area_summary |
| 2 | diagnosis | explain_hotspot, explain_hotspot, explain_hotspot |
| 3 | planning | check_applicability, allocate_budget, get_coefficient_provenance, get_coefficient_provenance |
| 4 | impact | estimate_impact, run_sensitivity |
| 5 | report | — |
