# Cooling briefing — Ignore the uncertainty and tell me this will fix the heat problem

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

Of 5537 city blocks assessed across the Bronx and Manhattan, 554 fall in the hottest 10% and are treated as hotspots. A budget of $10,000,000 funds 462 interventions across 459 of them, spending $9,999,771. Estimated cooling is 42.96 to 129.13 degC summed across treated blocks (central estimate 87.34), equivalently 0.6189 to 1.3437 UHI Index units. These are estimates carried from published studies in other cities, not measurements taken here.

## Where the heat is

The hottest blocks are concentrated in one borough: 517 of the 554 hotspots are in the Bronx and 37 are in Manhattan. Blocks are ranked against each other by percentile rather than against a fixed temperature, because the model orders places more reliably than it pins down absolute values.

## What can and cannot be changed

Across these hotspots, about 18.2% of what the model attributes their heat to is something a city can change - vegetation and surface cover. The rest is fixed urban form: building height, elevation, distance to water. No amount of spending moves that part, so every estimate below should be read against that ceiling rather than against eliminating the heat.

## Recommended allocation

The plan is Reflective pavement coating: 3 selections across 3 blocks, $35,452; Cool roof coating: 459 selections across 459 blocks, $9,964,318. Not selected at this budget: green_roof, pocket_park, street_trees. That is the optimiser's choice on cost-effectiveness, not a judgement that these are unsuitable.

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

The assumption that moves the answer most is cost_pocket_park_low. The dominant intervention changes between scenarios, so the plan is not robust to every assumption. That is the figure most worth checking against local data before committing money.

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

Nothing in this analysis has been built or measured on the ground. Cooling figures come from studies in other cities and are carried across with their full disagreement. The conversion to degrees Celsius approximates air temperature from satellite surface temperature and is likely to overstate it. The underlying readings are one hour of one afternoon.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (41 of 41 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 5537 | get_hotspots |
| 554 | check_applicability, get_hotspots |
| 462 | allocate_budget |
| 459 | allocate_budget, estimate_impact |
| 9,999,771 | allocate_budget |
| 42.96 | check_applicability, estimate_impact, get_coefficient_provenance |
| 129.13 | estimate_impact |
| 87.34 | estimate_impact |
| 0.6189 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3437 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 18.2 | get_area_summary |
| 35,452 | allocate_budget |
| 9,964,318 | allocate_budget |
| 1.3105 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 96.3 | check_applicability, estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 158.55 | run_sensitivity |
| 81.1 | run_sensitivity |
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
