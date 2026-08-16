# Cooling briefing — Give me a cooling plan for $10M

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

This strategy prioritizes 459 cells for heat mitigation from a scope of 554, with a total cost of 9999770.67 USD. The plan selects 459 cells for cool roof coatings and 3 cells for

## Where the heat is

This analysis identified 554 hotspots from a total of 5537 cells scored. These are primarily located in the Bronx, which contains 517 hotspots, and Manhattan, which contains 37. The highest-ranked locations include cell H0

## What can and cannot be changed

This briefing outlines the factors contributing to the heat profiles of blocks H0000, H0001, and H0002, all of which are in the 100.0 percentile rank for predicted heat.

**Fixed Urban Form

## Recommended allocation

The recommended plan prioritizes 462 selections across 459 cells, with a total cost of 9999770.67 USD against a budget of 10000000.0.

The plan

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

The assumption that most affects the analysis is the low-end cost estimate for pocket parks (`cost_pocket_park_low`). 

Under this scenario, the cooling figures range from 87.54 to 158.55, representing an

| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

This system is a tool for prioritization, not a predictive model. It identifies areas for potential intervention but does not guarantee specific cooling outcomes or the elimination of heat islands. The analysis has not been field-validated.

Because the provided dataset is empty, no site-specific temperature ranges or cooling estimates can be generated. Additionally, cool-roof recommendations are not based on measured albedo, as building shadows interfere with those readings.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (37 of 37 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 459 | allocate_budget, estimate_impact |
| 554 | check_applicability, get_hotspots |
| 9999770.67 | allocate_budget |
| 5537 | get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 462 | allocate_budget |
| 10000000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 35,452 | allocate_budget |
| 9,964,318 | allocate_budget |
| 42.96 | check_applicability, estimate_impact |
| 87.34 | estimate_impact |
| 129.13 | estimate_impact |
| 0.6189 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3105 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3437 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 96.3 | check_applicability, estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 87.54 | run_sensitivity |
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
