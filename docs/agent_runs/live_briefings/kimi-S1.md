# Cooling briefing — Give me a cooling plan for $10M

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The system scored 5537 cells and targeted the 90.0 percentile (554 cells), allocating the full 10000000.0 USD budget across 459 cells with 96.3 percent of funds directed to the actionable ceiling. The optimized selection deploys cool roof coating to 459 cells and reflective pavement coating to 3 cells, excluding green roofs, pocket parks, and street trees. Estimated surface temperature reductions range from 42.96 to 129.13 degrees, though this is a model estimate, not a field measurement, and the translation to air temperature benefits remains uncertain.

## Where the heat is

The system flagged 554

## What can and cannot be changed



## Recommended allocation

**Recommended plan**

The optimized strategy targets the full scope, selecting 462 interventions across 459 cells and committing 9,999,770.67 USD against the 10,000,000.0 USD budget.

Cool-roof coating dominates the selection: 459 interventions covering 459 cells and 370.41 thousand m² of roof, accounting for 9,964,318.18 USD.

Reflective pavement coating makes up the balance: 3 interventions covering 3 cells and 4.73 thousand m² of pavement, costing 35,452.49 USD.

**What was not selected**

Green roofs, pocket parks, and street trees were not selected.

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

**Data Unavailable**

The system received an empty dataset. No surface temperatures, geographic coordinates, building footprints, or vegetation indices are on record.

**Implications**

Without these inputs, this briefing cannot:
- Identify heat hotspots or their locations.
- State temperature values or cooling ranges.
- Prioritize zones for intervention.

**Next Step**

Provide the structured data file containing the scene’s metrics to enable analysis.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (42 of 42 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 5537 | get_hotspots |
| 90.0 | check_applicability, get_hotspots |
| 554 | check_applicability, get_hotspots |
| 10000000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 459 | allocate_budget, estimate_impact |
| 96.3 | check_applicability, estimate_impact |
| 42.96 | check_applicability, estimate_impact, get_coefficient_provenance |
| 129.13 | estimate_impact |
| 462 | allocate_budget |
| 9,999,770.67 | allocate_budget |
| 10,000,000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 370.41 | allocate_budget |
| 9,964,318.18 | allocate_budget |
| 4.73 | allocate_budget, check_applicability, get_coefficient_provenance |
| 35,452.49 | allocate_budget |
| 35,452 | allocate_budget |
| 9,964,318 | allocate_budget |
| 87.34 | estimate_impact |
| 0.6189 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3105 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3437 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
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
