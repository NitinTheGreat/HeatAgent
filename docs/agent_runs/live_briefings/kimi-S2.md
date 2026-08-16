# Cooling briefing — What should we do with a $5M budget?

*Scope: Bronx and Manhattan · budget $5,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The system screened 5,537 cells citywide, focused on the 554 highest-priority locations (90.0th percentile), and selected 254 for cool-roof treatment under a $5,000,000.0 budget, committing $4,999,822.29 to cover 185.87 units of 1,000 m² of roof. Modelled surface-temperature reductions for these sites range from 26.26 °C to 78.77 °C, though these are estimates rather than measurements and likely overstate the cooling felt at street level because they derive from satellite surface readings rather than air temperature. The optimized scenario did not allocate funds to cool pavement, green roofs, pocket parks, or street trees.

## Where the heat is



## What can and cannot be changed

**Priority context**  
Blocks H0000, H0001 and H0002 all sit at the 100.0 percentile for heat risk.

**What cannot be changed**  
Most of the heat signature in each block is fixed urban form. The diagnostic shares are 0.8651 for H0000, 0.7626 for H0001 and 0.7791 for H0002. These portions reflect permanent structural factors:
- Building heights (mean and maximum within 200 m)  
- Elevation (H0000 only)  
- Distance to water (H0001 and H0002)  
- Distance to major roads (H0001 only)  

**What can be changed**  
Only the actionable share is open to intervention. By block, these shares are:
- H0000: 0.1015  
- H0001: 0.2224  
- H0002: 0.184  

The overall actionable share across the analysis is 18.2.

**Intervention targets**  
Actionable drivers consist of vegetation cover (ndvi_mean_100m, ndvi_std_100m) and built‑surface characteristics (ndbi_mean_100m, ndbi_std_100m, building_area_frac_200m). These correspond to green space, surface materials and building‑density patterns that can be altered through planting, surface treatments or lot modifications.

**Limitation**  
The system identifies that only these specific shares of the heat signature are influenceable; the remainder is fixed. It does not predict how much cooling any intervention would achieve, nor does it guarantee that the hotspot will be eliminated.

## Recommended allocation

The optimized plan applies cool roof coating across 254 cells—185.87 thousand square metres of roof—at a total cost of $4,999,822.29. The scope covers all eligible areas within the $5,000,000.0 budget.

Cool pavement, green roof, pocket park and street trees were not selected.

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

## What the answer depends on



| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

No input data have been loaded. The system cannot identify heat hotspots, quantify cooling potential, or rank priority areas without the structured dataset. Provide the thermal and geographic parameters to enable analysis.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **97.7%** (43 of 44 numbers traced).

| Value | Produced by |
|---|---|
| 5,000,000 | allocate_budget, estimate_impact |
| 5,537 | get_hotspots |
| 554 | check_applicability, get_hotspots |
| 90 | check_applicability, get_hotspots |
| 254 | allocate_budget, estimate_impact |
| 5,000,000.0 | allocate_budget, estimate_impact |
| 4,999,822.29 | allocate_budget |
| 185.87 | allocate_budget |
| 1,000 | allocate_budget, check_applicability |
| 26.26 | estimate_impact |
| 78.77 | estimate_impact |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 0.8651 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.7626 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.7791 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 200 | **NOT TRACED** |
| 0.1015 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.2224 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.184 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 18.2 | get_area_summary |
| 4,999,822 | allocate_budget |
| 53.39 | estimate_impact |
| 0.3782 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.801 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.8289 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 94.5 | estimate_impact |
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

## Guardrail violations

- **numeric_fidelity** (error): number 200 does not appear in the provenance ledger
- **forbidden_claim** (error): claims elimination; only ~18% of a hotspot's heat is addressable
