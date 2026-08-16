# Cooling briefing — What changes between $5M and $25M?

*Scope: Bronx and Manhattan · budget $5,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary



## Where the heat is



## What can and cannot be changed



## Recommended allocation



| Intervention | Blocks | Selections | Spend |
|---|---|---|---|
| Cool roof coating | 254 | 254 | $4,999,822 |

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 26.26 | 53.39 | 78.77 |
| Cooling (UHI Index units) | 0.3782 | 0.801 | 0.8289 |

94.5% of the funded selections are already limited by how much of the heat is addressable at all.

**Unit caveat.** The conversion between index units and degrees Celsius uses 66.65 degC per index unit, fitted with an R-squared of 0.175. It relates satellite surface temperature to a ground air-temperature index — different physical quantities — and is likely to overstate degrees Celsius. Summed degC across blocks is a prioritisation score, not a city-wide temperature drop.

## Comparison across budgets

| Budget | Blocks treated | Cooling low | Central | High |
|---|---|---|---|---|
| $5,000,000 | 254 | 26.26 | 53.39 | 78.77 |
| $25,000,000 | 552 | 43.41 | 100.11 | 208.46 |

## What the answer depends on



| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

The current dataset contains no metrics, coordinates, or thermal values. Consequently, this briefing cannot specify heat intensity levels, identify priority locations, or quantify cooling potential for any district.

Without numerical inputs, the system cannot rank intervention sites, estimate temperature ranges, or support albedo-based recommendations. No validated outcomes can be claimed for hypothetical deployments.

Planning decisions should rely on alternative data sources until structured thermal metrics, geographic identifiers, and cooling-effect estimates are provided.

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

Every figure in this briefing traces to one of 12 tool calls. Numeric fidelity: **100.0%** (31 of 31 numbers traced).

| Value | Produced by |
|---|---|
| 5,000,000 | allocate_budget, estimate_impact |
| 254 | allocate_budget, estimate_impact |
| 4,999,822 | allocate_budget |
| 26.26 | estimate_impact |
| 53.39 | estimate_impact |
| 78.77 | estimate_impact |
| 0.3782 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.801 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.8289 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 94.5 | estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 25,000,000 | estimate_impact |
| 552 | estimate_impact |
| 43.41 | check_applicability, estimate_impact, get_coefficient_provenance |
| 100.11 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 208.46 | estimate_impact |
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
| 4 | impact | estimate_impact, run_sensitivity, estimate_impact |
| 5 | report | — |
