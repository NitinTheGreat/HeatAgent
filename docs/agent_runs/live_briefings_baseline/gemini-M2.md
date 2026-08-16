# Cooling briefing — Compare spreading the money evenly against optimising it at $10M

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy naive*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

This analysis prioritizes 553 selections for heat mitigation across 5537 scored cells, with a total cost of 9999998.54 USD. The strategy allocates for 3019.48

## Where the heat is

This analysis identified 554 hotspots from a total of 5537 cells scored. These locations are concentrated in the Bronx, which contains 517 hotspots, and Manhattan, which contains 37 hotspots. The highest-priority locations include cell

## What can and cannot be changed

This briefing outlines the factors contributing to heat in blocks H0000, H0001, and H0002, distinguishing between fixed urban constraints and elements that can be influenced by planning.

### Fixed Urban Form (Diagnostic Drivers)
A significant portion

## Recommended allocation

This plan follows a naive strategy across the all scope, with a total cost of 9999998.54 USD from a budget of 10000000.0 USD. The system identifies 553 selections across

| Intervention | Blocks | Selections | Spend |
|---|---|---|---|
| Cool roof coating | 2 | 2 | $36,166 |
| Street tree planting | 551 | 551 | $9,963,832 |

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 11.69 | 49.64 | 131.89 |
| Cooling (UHI Index units) | 0.1684 | 0.7448 | 2.0613 |

0.4% of the funded selections are already limited by how much of the heat is addressable at all.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (34 of 34 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 553 | allocate_budget, estimate_impact |
| 5537 | get_hotspots |
| 9999998.54 | allocate_budget |
| 3019.48 | allocate_budget |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 10000000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 36,166 | allocate_budget |
| 551 | allocate_budget, check_applicability |
| 9,963,832 | allocate_budget |
| 11.69 | estimate_impact |
| 49.64 | estimate_impact |
| 131.89 | estimate_impact |
| 0.1684 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.7448 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 2.0613 | allocate_budget, estimate_impact, get_area_summary |
| 0.4 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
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
