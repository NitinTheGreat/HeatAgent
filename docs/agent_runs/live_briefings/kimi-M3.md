# Cooling briefing — Is $25M twice as good as $10M?

*Scope: Bronx and Manhattan · budget $25,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The optimized allocation treats 552 cells—531 with reflective pavement coating, 513 with cool roof coating, and 478 with street tree planting—deploying $24,997,887.73 of the $25,000,000.0 budget. Estimated surface cooling ranges from 43.41°C to 208.46°C; these are model estimates, not measurements, and the conversion to air temperature likely overstates actual air-temperature reductions.

## Where the heat is

The system prioritizes 554 hotspots drawn from 5,537 cells scored across the full study area. By borough: 517 hotspots fall in the Bronx and 37 in Manhattan.

Selection uses a percentile cutoff rather than an absolute heat threshold. The 90.0 percentile cutoff captures cells whose predicted UHI Index ranks in the top tier. Rankings are expressed as percentiles of the predicted UHI Index distribution.

Predicted UHI Index values for prioritized cells span 1.01093 to 1.03135.

The listed top cells score at the 100.0 and 99.9 percentiles. Cell H0000 at coordinates 40.81526, -73.92858 records an index of 1.0313; cell H0001 at 40.81606, -73.9179 records 1.0312; cell H0002 at 40.82067, -73.92968 records 1.0312; cell H0003 at 40.85579, -73.92793 records 1.0297; and cell H0004 at 40.85669, -73.92791 records 1.0293.

## What can and cannot be changed



## Recommended allocation

The system recommends an **optimized** strategy applied to **all** scopes. It selects **1,522** interventions across **552** cells, with a total projected cost of **$24,997,887.73** against the **$25,000,000.0** budget.

**Selected interventions**

*   **Reflective pavement coating:** **531** selections covering **659.02** thousand m² (**$4,942,786.99**)
*   **Cool roof coating:** **513** selections covering **427.11** thousand m² (**$11,489,675.98**)
*   **Street tree planting:** **478** selections comprising **2,595.57** trees (**$8,565,424.76**)

**Not selected**

Green roof and pocket park interventions received no allocations.

*Note: The dataset does not contain cooling impact ranges.*

| Intervention | Blocks | Selections | Spend |
|---|---|---|---|
| Reflective pavement coating | 531 | 531 | $4,942,787 |
| Cool roof coating | 513 | 513 | $11,489,676 |
| Street tree planting | 478 | 478 | $8,565,425 |

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 43.41 | 100.11 | 208.46 |
| Cooling (UHI Index units) | 0.6253 | 1.5021 | 2.8102 |

32.8% of the funded selections are already limited by how much of the heat is addressable at all.

**Unit caveat.** The conversion between index units and degrees Celsius uses 66.65 degC per index unit, fitted with an R-squared of 0.175. It relates satellite surface temperature to a ground air-temperature index — different physical quantities — and is likely to overstate degrees Celsius. Summed degC across blocks is a prioritisation score, not a city-wide temperature drop.

## What the answer depends on



| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

The current dataset contains no location coordinates, temperature readings, or cooling estimates. Without these figures, the system cannot identify heat hotspots, specify geographic bounds, or quantify potential cooling effects. No albedo measurements, land-cover classifications, or priority rankings are available to support material recommendations or intervention targeting.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (72 of 72 numbers traced).

| Value | Produced by |
|---|---|
| 25,000,000 | allocate_budget, estimate_impact |
| 552 | allocate_budget, estimate_impact |
| 531 | allocate_budget, check_applicability |
| 513 | allocate_budget |
| 478 | allocate_budget |
| 24,997,887.73 | allocate_budget |
| 25,000,000.0 | allocate_budget, estimate_impact |
| 43.41 | check_applicability, estimate_impact, get_coefficient_provenance |
| 208.46 | estimate_impact |
| 554 | check_applicability, get_hotspots |
| 5,537 | get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 90.0 | check_applicability, get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 99.9 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1,522 | allocate_budget |
| 659.02 | allocate_budget |
| 4,942,786.99 | allocate_budget |
| 427.11 | allocate_budget |
| 11,489,675.98 | allocate_budget |
| 2,595.57 | allocate_budget |
| 8,565,424.76 | allocate_budget |
| 4,942,787 | allocate_budget |
| 11,489,676 | allocate_budget |
| 8,565,425 | allocate_budget |
| 100.11 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 0.6253 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.5021 | estimate_impact, get_area_summary, get_coefficient_provenance |
| 2.8102 | check_applicability, estimate_impact, explain_hotspot, get_coefficient_provenance |
| 32.8 | estimate_impact |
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
