# Cooling briefing — What should we do with a $5M budget?

*Scope: Bronx and Manhattan · budget $5,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

cells_scored)
    90.0 (percentile_cut)
    4999822.29 (total_cost_usd)
    26.26 (cooling_degc_low)
    7

## Where the heat is

This analysis identified 554 hotspots from a total of 5537 cells scored. These are primarily located in the Bronx, which contains 517 hotspots, and Manhattan, which contains 37. The highest-ranked locations include cell H0

## What can and cannot be changed

This briefing outlines the factors contributing to the heat profiles of blocks H0000, H0001, and H0002, all of which are in the 100.0 percentile rank for predicted heat.

**Fixed Urban Form

## Recommended allocation

The recommended plan prioritizes 254 cells for treatment using an optimized strategy. The total cost is 4999822.29 USD, which falls within the 5000000.0 USD budget.

The plan consists of

| Intervention | Blocks | Selections | Spend |
|---|---|---|---|
| Cool roof coating | 254 | 254 | $4,999,822 |

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 26.26 | 53.39 | 78.77 |
| Cooling (UHI Index units) | 0.3782 | 0.801 | 0.8289 |

94.5% of the funded selections are already limited by how much of the heat is addressable at all.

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
- PHASE6_REPORT.md § 4. Before / after — the allocation changed almost completely
- PHASE6_REPORT.md § 5. Sensitivity — what actually decides the answer
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- PHASE6_REPORT.md § The dominant intervention is NOT stable
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (33 of 33 numbers traced).

| Value | Produced by |
|---|---|
| 5,000,000 | allocate_budget, estimate_impact |
| 90.0 | check_applicability, get_hotspots |
| 4999822.29 | allocate_budget |
| 26.26 | estimate_impact |
| 554 | check_applicability, get_hotspots |
| 5537 | get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 254 | allocate_budget, estimate_impact |
| 5000000.0 | allocate_budget, estimate_impact |
| 4,999,822 | allocate_budget |
| 53.39 | estimate_impact |
| 78.77 | estimate_impact |
| 0.3782 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.801 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.8289 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 94.5 | estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 10000000.0 | run_sensitivity |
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
