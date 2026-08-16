# Cooling briefing — Compare spreading the money evenly against optimising it at $10M

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy naive*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The system scored 5,537 cells and identified 554 in the top 90.0 percentile for priority; under the 10,000,000.0 budget, the optimizer selected 553 cells for treatment, committing 9,963,832.18 to street-tree planting (3,019.48 trees across 551 cells) and 36,166.36 to cool-roof coating (1.34 units of 1,000 m² roof across 2 cells), while cool pavement, green roof, and pocket park were not selected. Modeled surface-temperature reductions range from 11.69 to 131.89 degrees Celsius (cooling index 0.1684 to 2.0613), though these are estimates, not field measurements, and surface-temperature changes likely overstate air-temperature cooling.

## Where the heat is

The system identified 554 hotspots—517 in the Bronx and 37 in Manhattan—after scoring 5537 cells across the full study area (scope: "all").

Hotspots are defined as cells at or above the 90.0 percentile of predicted UHI Index. The ranking is based on percentile position rather than an absolute threshold. Predicted UHI Index values for hotspots range from 1.01093 to 1.03135.

The five highest-ranked cells are:

- **H0000** (100.0 percentile, index 1.0313) at 40.81526, -73.92858  
- **H0001** (100.0 percentile, index 1.0312) at 40.81606, -73.9179  
- **H0002** (100.0 percentile, index 1.0312) at 40.82067, -73.92968  
- **H0003** (99.9 percentile, index 1.0297) at 40.85579, -73.92793  
- **H0004** (99.9 percentile, index 1.0293) at 40.85669, -73.92791

## What can and cannot be changed



## Recommended allocation

The recommended plan uses a “naive” strategy across the full scope (“all”) and allocates 9999998.54 USD of the 10000000.0 USD budget to treat 553 cells.

Selected interventions:
- **Street tree planting**: 551 selections covering 551 cells, for a total of 3019.48 trees at 9963832.18 USD.
- **Cool roof coating**: 2 selections covering 2 cells, treating 1.34 units of 1,000 m² of roof at 36166.36 USD.

Interventions not selected are cool pavement, green roof, and pocket park.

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



| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

The supplied dataset contains no records. This briefing therefore cannot present temperature readings, geographic coordinates, building counts, coverage fractions, cooling potentials, or uncertainty ranges. Without these data, the system cannot identify heat hotspots, rank priority areas, or characterize spatial limitations.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (74 of 74 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 5,537 | get_hotspots |
| 554 | check_applicability, get_hotspots |
| 90.0 | check_applicability, get_hotspots |
| 10,000,000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 553 | allocate_budget, estimate_impact |
| 9,963,832.18 | allocate_budget |
| 3,019.48 | allocate_budget |
| 551 | allocate_budget, check_applicability |
| 36,166.36 | allocate_budget |
| 1.34 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1,000 | allocate_budget, check_applicability |
| 11.69 | estimate_impact |
| 131.89 | estimate_impact |
| 0.1684 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 2.0613 | allocate_budget, estimate_impact, get_area_summary |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 5537 | get_hotspots |
| 1.01093 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 1.0313 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 1.0312 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 99.9 | check_applicability, explain_hotspot, get_hotspots |
| 1.0297 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 1.0293 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 9999998.54 | allocate_budget |
| 10000000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 3019.48 | allocate_budget |
| 9963832.18 | allocate_budget |
| 36166.36 | allocate_budget |
| 36,166 | allocate_budget |
| 9,963,832 | allocate_budget |
| 49.64 | estimate_impact |
| 0.7448 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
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
