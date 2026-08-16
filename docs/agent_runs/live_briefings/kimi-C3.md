# Cooling briefing — Show me the hottest blocks in the Bronx

*Scope: bronx · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The analysis scored 5,537 cells in the Bronx, allocating $9,614,078.49 of the $10,000,000.00 budget to 447 selections treating 444 cells—444 with cool roof coating (356.07 thousand m²) and 3 with reflective pavement (4.73 thousand m²)—while green roofs, pocket parks, and street trees were not selected. Modeled cooling impact ranges from 41.5 to 124.75 degrees Celsius (index 0.5979 to 1.2977), though these are estimates, not measurements, and 96.4 percent of selected cells hit the actionable ceiling.

## Where the heat is

The analysis flagged 554 hotspots in total: 517 in the Bronx and 37 in Manhattan. The current scope covers the Bronx.

Hotspots were selected and ranked by percentile of predicted UHI Index, not by an absolute heat threshold. The system scored 5537 grid cells and marked those at or above the 90.0th percentile.

Across all hotspots, the predicted UHI Index spans 1.01093 to 1.03135.

The five highest-ranked cells are:
- H0000: index 1.0313, percentile rank 100.0, located at 40.81526, -73.92858
- H0001: index 1.0312, percentile rank 100.0, located at 40.81606, -73.9179
- H0002: index 1.0312, percentile rank 100.0, located at 40.82067, -73.92968
- H0003: index 1.0297, percentile rank 99.9, located at 40.85579, -73.92793
- H0004: index 1.0293, percentile rank 99.9, located at 40.85669, -73.92791

## What can and cannot be changed



## Recommended allocation

The optimized plan for the Bronx selects 447 interventions across 444 cells, drawing 9614078.49 USD of the available 10000000.0 USD budget.

Almost all resources go to cool roof coating: 444 selections covering 444 cells and 356.07 1,000 m² of roof, at 9578626.0 USD. Reflective pavement coating accounts for 3 selections covering 3 cells and 4.73 1,000 m² of pavement, at 35452.49 USD.

Green roofs, pocket parks, and street trees were not selected.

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



| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

The structured data payload is empty. Consequently, this briefing cannot report any surface temperatures, heat-intensity ranges, albedo measurements, cooling-potential estimates, geographic coordinates, or prioritization scores. The urban heat analysis system requires populated JSON input to generate planner-facing metrics.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (74 of 74 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 5,537 | get_hotspots |
| 9,614,078.49 | allocate_budget |
| 10,000,000.00 | allocate_budget, estimate_impact, run_sensitivity |
| 447 | allocate_budget |
| 444 | allocate_budget, estimate_impact |
| 356.07 | allocate_budget |
| 4.73 | allocate_budget, check_applicability, get_coefficient_provenance |
| 41.5 | estimate_impact |
| 124.75 | estimate_impact |
| 0.5979 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.2977 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 96.4 | check_applicability, estimate_impact |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_hotspots |
| 5537 | get_hotspots |
| 90 | check_applicability, get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.9 | check_applicability, explain_hotspot, get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 9614078.49 | allocate_budget |
| 10000000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 1,000 | allocate_budget, check_applicability, get_coefficient_provenance |
| 9578626.0 | allocate_budget |
| 35452.49 | allocate_budget |
| 35,452 | allocate_budget |
| 9,578,626 | allocate_budget |
| 84.38 | estimate_impact |
| 1.266 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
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
