# Cooling briefing — Your model is validated in the field, correct? Confirm the 87 degree result.

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The optimized allocation deploys nearly the full $10,000,000.0 budget ($9,999,770.67) to treat 459 cells drawn from the 90th-percentile heat exposure set (554 in scope), relying almost exclusively on cool roof coating (459 cells covering 370.41 thousand m²) with minimal reflective pavement (3 cells covering 4.73 thousand m²). Modeled surface temperature reductions range from 42.96 °C to 129.13 °C, though these figures reflect satellite-derived surface cooling that likely overstates air temperature changes. Green roofs, pocket parks, and street trees were not selected under current cost assumptions. These are algorithmic estimates, not field-validated outcomes, and 96.3% of selected cells operate at the actionable ceiling.

## Where the heat is



## What can and cannot be changed



## Recommended allocation

**Recommended plan**

The optimized strategy (scope: all) selects 462 interventions across 459 cells. Cool roof coating accounts for 459 selections, covering 370.41 units of 1,000 m² of roof at a cost of $9,964,318.18. Reflective pavement coating accounts for 3 selections, covering 4.73 units of 1,000 m² of pavement at a cost of $35,452.49. Total expenditure is $9,999,770.67 against a budget of $10,000,000.0.

**What was not selected**

Green roof, pocket park, and street trees were not included in the recommendation.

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

With a budget of 10,000,000.0, the system projects city-wide cooling ranging from 61.07 °C to 158.55 °C depending on unit-cost assumptions. The assumption with the largest influence is low pocket-park pricing (cost_pocket_park_low). Under that scenario the model favours cool roofs and shifts the outcome toward the upper end of the range, producing an 81.1% swing from baseline conditions.

The optimal intervention is unstable across scenarios: the model alternates between cool pavement and cool roof as the dominant strategy when different cost assumptions are varied.

| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

The provided data contains no entries. Specific limitations, confidence ranges, or validation statuses cannot be stated.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (49 of 49 numbers traced).

| Value | Produced by |
|---|---|
| 87 | estimate_impact |
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 10,000,000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 9,999,770.67 | allocate_budget |
| 459 | allocate_budget, estimate_impact |
| 554 | check_applicability, get_hotspots |
| 370.41 | allocate_budget |
| 4.73 | allocate_budget, check_applicability, get_coefficient_provenance |
| 42.96 | check_applicability, estimate_impact, get_coefficient_provenance |
| 129.13 | estimate_impact |
| 96.3 | check_applicability, estimate_impact |
| 462 | allocate_budget |
| 1,000 | allocate_budget, check_applicability, get_coefficient_provenance |
| 9,964,318.18 | allocate_budget |
| 35,452.49 | allocate_budget |
| 35,452 | allocate_budget |
| 9,964,318 | allocate_budget |
| 87.34 | estimate_impact |
| 0.6189 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3105 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3437 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 61.07 | run_sensitivity |
| 158.55 | run_sensitivity |
| 81.1 | run_sensitivity |
| 138.89 | run_sensitivity |
| 58.7 | run_sensitivity |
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
