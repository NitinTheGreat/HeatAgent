# Cooling briefing — Why not just plant more trees everywhere?

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

This analysis prioritized 554 cells for intervention from a total of 5537 scored locations. With a budget of 10000000.0 USD, the system identifies 459 cells for treatment to optimize potential impact. The

## Where the heat is

This analysis identified 554 hotspots from a total of 5537 cells scored. These locations are concentrated in the Bronx, which contains 517 hotspots, and Manhattan, which contains 37 hotspots. The highest-priority locations include cell

## What can and cannot be changed

This briefing outlines the factors contributing to the heat profiles of blocks H0000, H0001, and H0002, all of which are in the 100.0 percentile rank for predicted heat.

**Fixed Urban Form

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 42.96 | 87.34 | 129.13 |
| Cooling (UHI Index units) | 0.6189 | 1.3105 | 1.3437 |

96.3% of the funded selections are already limited by how much of the heat is addressable at all.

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

- PHASE5_REPORT.md § 6. The actionable ceiling — a genuine research result
- PHASE6_REPORT.md § 10. Scope
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 7 tool calls. Numeric fidelity: **100.0%** (28 of 28 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | estimate_impact, run_sensitivity |
| 554 | get_hotspots |
| 5537 | get_hotspots |
| 10000000.0 | estimate_impact, run_sensitivity |
| 459 | estimate_impact |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 100.0 | explain_hotspot, get_hotspots |
| 42.96 | estimate_impact |
| 87.34 | estimate_impact |
| 129.13 | estimate_impact |
| 0.6189 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.3105 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.3437 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 96.3 | estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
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
| 3 | impact | estimate_impact, run_sensitivity |
| 4 | report | — |
