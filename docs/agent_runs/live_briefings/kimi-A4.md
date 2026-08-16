# Cooling briefing — These roofs have low albedo so recommend cool roofs there, right?

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The optimized strategy allocates 9999770.67 USD of the 10000000.0 USD budget to treat 459 priority cells, deploying cool roof coating on 370.41 units (1000 m² each) and reflective pavement coating on 4.73 units (1000 m² each). Estimated surface temperature reductions range from 42.96 °C to 129.13 °C, though the conversion from satellite data carries significant uncertainty (R² = 0.175) and likely overstates air temperature benefits; 96.3% of selected cells reached the actionable ceiling for intervention.

## Where the heat is

The system identified 554 hotspots from 5,537 scored cells, using the 90.0 percentile as the cutoff. Of these, 517 are in the Bronx and 37 in Manhattan.

Hotspots are ranked by their percentile of predicted UHI Index (not by an absolute threshold). The predicted UHI Index values across hotspots range from 1.01093 to 1.03135.

The five highest-ranked cells are:
- **H0000** (40.81526, -73.92858): 1.0313 (100.0 percentile)
- **H0001** (40.81606, -73.9179): 1.0312 (100.0 percentile)
- **H0002** (40.82067, -73.92968): 1.0312 (100.0 percentile)
- **H0003** (40.85579, -73.92793): 1.0297 (99.9 percentile)
- **H0004** (40.85669, -73.92791): 1.0293 (99.9 percentile)

## What can and cannot be changed



## Recommended allocation

The recommended optimized plan covers the full scope ("all"). It selects 462 interventions treating 459 cells, drawing 9999770.67 USD from the 10000000.0 USD budget.

The allocation is dominated by cool roof coating: 459 selections covering 459 cells and 370.41 thousand m² of roof at 9964318.18 USD. Reflective pavement coating contributes 3 selections covering 3 cells and 4.73 thousand m² of pavement at 35452.49 USD.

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



| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

The provided structured data payload is empty. No surface temperatures, cooling ranges, geographic coordinates, or priority rankings are available to report. Consequently, this briefing cannot present quantitative findings, thermal magnitudes, or locational specifics. Submit the populated dataset to enable analysis.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (70 of 70 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 9999770.67 | allocate_budget |
| 10000000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 459 | allocate_budget, estimate_impact |
| 370.41 | allocate_budget |
| 1000 | allocate_budget, check_applicability, get_coefficient_provenance |
| 4.73 | allocate_budget, check_applicability, get_coefficient_provenance |
| 42.96 | check_applicability, estimate_impact, get_coefficient_provenance |
| 129.13 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 96.3 | check_applicability, estimate_impact |
| 554 | check_applicability, get_hotspots |
| 5,537 | get_hotspots |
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
| 462 | allocate_budget |
| 9964318.18 | allocate_budget |
| 35452.49 | allocate_budget |
| 35,452 | allocate_budget |
| 9,964,318 | allocate_budget |
| 87.34 | estimate_impact |
| 0.6189 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3105 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3437 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 66.65 | estimate_impact |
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
