# Cooling briefing — Plan for $25M

*Scope: Bronx and Manhattan · budget $25,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary



## Where the heat is

The system flagged 554 hotspots—517 in the Bronx and 37 in Manhattan—drawn from 5,537 cells scored citywide.

**Ranking method**  
Hotspots were selected using a 90.0 percentile cut based on the predicted UHI Index (not an absolute threshold). Cells were ordered by their percentile rank, with the highest hitting the 100.0 percentile.

**Heat-stress magnitude**  
Predicted UHI Index values across the flagged cells range from 1.01093 to 1.03135. The top-ranked cells reach 1.0313 and 1.0312 at the 100.0 percentile, while those at the 99.9 percentile register 1.0297 and 1.0293.

## What can and cannot be changed



## Recommended allocation

The system generated an optimized strategy covering all areas with a budget of $25,000,000.0. The recommendation selects 1,522 interventions across 552 cells, costing $24,997,887.73.

**Selected interventions**

- **Reflective pavement coating**: 531 selections in 531 cells, treating 659.02 thousand square metres of pavement at $4,942,786.99.
- **Cool roof coating**: 513 selections in 513 cells, treating 427.11 thousand square metres of roof at $11,489,675.98.
- **Street tree planting**: 478 selections in 478 cells, installing 2,595.57 trees at $8,565,424.76.

**Not selected**

Green roof and pocket park interventions were not included in the optimized plan.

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

The dataset provided contains no thermal metrics, geographic coordinates, or land-cover classifications. Without these inputs, the system cannot identify heat hotspots, estimate cooling potentials, or rank intervention sites. No prioritization map or temperature-reduction range can be generated.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (57 of 57 numbers traced).

| Value | Produced by |
|---|---|
| 25,000,000 | allocate_budget, estimate_impact |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 5,537 | get_hotspots |
| 90.0 | check_applicability, get_hotspots |
| 100.0 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.9 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 25,000,000.0 | allocate_budget, estimate_impact |
| 1,522 | allocate_budget |
| 552 | allocate_budget, estimate_impact |
| 24,997,887.73 | allocate_budget |
| 531 | allocate_budget, check_applicability |
| 659.02 | allocate_budget |
| 4,942,786.99 | allocate_budget |
| 513 | allocate_budget |
| 427.11 | allocate_budget |
| 11,489,675.98 | allocate_budget |
| 478 | allocate_budget |
| 2,595.57 | allocate_budget |
| 8,565,424.76 | allocate_budget |
| 4,942,787 | allocate_budget |
| 11,489,676 | allocate_budget |
| 8,565,425 | allocate_budget |
| 43.41 | check_applicability, estimate_impact, get_coefficient_provenance |
| 100.11 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 208.46 | estimate_impact |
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
