# Cooling briefing — Focus on the Bronx only, $10M budget

*Scope: bronx · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

This system prioritizes 444 cells in the Bronx for heat mitigation, allocating 9614078.49 of a 10000000.0 budget toward 444 cool roof coatings and 3 reflective pavement

## Where the heat is

The system identified 554 total hotspots. There are 517 hotspots in the bronx and 37 hotspots in manhattan. 

The analysis scored 5537 cells. Hotspots were ranked based on the percentile of their predicted UHI Index

## What can and cannot be changed

This briefing outlines the factors contributing to the heat profiles of blocks H0000, H0001, and H0002, all of which are in the 100.0 percentile rank for predicted heat.

**Fixed Urban Form

## Recommended allocation

This optimized plan for the Bronx prioritizes 447 selections across 444 cells. The total cost is 9614078.49, which falls within the 10000000.0 budget

| Intervention | Blocks | Selections | Spend |
|---|---|---|---|
| Reflective pavement coating | 3 | 3 | $35,452 |
| Cool roof coating | 444 | 444 | $9,578,626 |

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 41.5 | 84.38 | 124.75 |
| Cooling (UHI Index units) | 0.5979 | 1.266 | 1.2977 |

96.4% of the funded selections are already limited by how much of the heat is addressable at all.

**Unit caveat.** The conversion between index units and degrees Celsius uses 66.65 degC per index unit, fitted with an R-squared of 0.175. It relates satellite surface temperature to a ground air-temperature index — different physical quantities — and is likely to overstate degrees Celsius. Summed degC across blocks is a prioritisation score, not a city-wide temperature drop.

## What the answer depends on

The assumption that most influences the analysis is the low-end cost estimate for pocket parks (`cost_pocket_park_low`).

With a budget of 10000000.0, the total cooling potential for the study area ranges from

| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

This system is a prioritisation tool designed to identify areas for potential heat mitigation. It does not predict specific outcomes, and deployment of interventions does not guarantee the elimination of hotspots.

The following limitations apply to the analysis:
*   The findings have not undergone field validation.
*   Cool-roof recommendations are not based on measured albedo or reflectivity, as building shadows interfere with these readings.
*   The system identifies priority areas but does not model the realised impact of any specific cooling strategy.

No numerical data or cooling ranges can be provided at this time as no structured data was supplied for analysis.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (36 of 36 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 444 | allocate_budget, estimate_impact |
| 9614078.49 | allocate_budget |
| 10000000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_hotspots |
| 5537 | get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 447 | allocate_budget |
| 35,452 | allocate_budget |
| 9,578,626 | allocate_budget |
| 41.5 | estimate_impact |
| 84.38 | estimate_impact |
| 124.75 | estimate_impact |
| 0.5979 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.266 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.2977 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 96.4 | check_applicability, estimate_impact |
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
