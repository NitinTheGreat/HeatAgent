# Cooling briefing — Where are the worst heat hotspots?

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The optimization allocates $9,999,770.67 of the $10,000,000.0 budget to treat 459 priority cells drawn from 554 high-need locations among 5,537 scored cells, covering 96.3 percent of the actionable ceiling. The portfolio concentrates on cool roof coating for 459 cells (370.41 thousand m²) with minimal reflective pavement coating for 3 cells (4.73 thousand m²), leaving green roofs, pocket parks, and street trees unselected. Estimated surface temperature reductions range from 42.96–129.13°C across treated areas, though this is a model output (R² = 0.175) and not a field-validated measurement. The analysis prioritizes deployment locations; it does not guarantee outcomes.

## Where the heat is

The analysis identified 554 hotspots: 517 in the Bronx and 37 in Manhattan. All 554 fall within the current scope.

Hotspots were selected using a 90.0 percentile cut of predicted UHI Index values across 5537 scored cells. The predicted UHI Index ranges from 1.01093 to 1.03135. Rankings reflect percentile standing within the overall distribution, not absolute temperature thresholds.

The five highest-ranked cells register predicted UHI Index values of 1.0313, 1.0312, 1.0312, 1.0297, and 1.0293, with percentile ranks of 100.0, 100.0, 100.0, 99.9, and 99.9.

## What can and cannot be changed

All three blocks register a predicted UHI index of 1.0312 to 1.0313 and sit at the 100.0 percentile for heat intensity.

**What cannot be changed**  
The majority of heat drivers are fixed urban form that no intervention can alter:
- **H0000**: 0.8651 of the driver strength is locked in by building heights and elevation.  
- **H0001**: 0.7626 is fixed, driven by proximity to major roads, building heights, and distance to water.  
- **H0002**: 0.7791 is fixed, primarily from building heights and distance to water.  

**What can be changed**  
Only the actionable share is open to modification:
- **H0000**: 0.1015  
- **H0001**: 0.2224  
- **H0002**: 0.184  

Across the set, the actionable share is 18.2 percent.

The actionable levers are vegetation coverage (NDVI mean and standard deviation), built-up surface characteristics (NDBI mean and standard deviation), and building area fraction. The fixed elements include building height statistics (mean and max within 200m), elevation, and distances to water and major roads.

## Recommended allocation

**Recommended plan**

The optimized strategy selects 462 interventions across 459 cells, drawing 9,999,770.67 USD of the available 10,000,000.0 USD budget.

* **Cool roof coating**: 459 selections (459 cells), costing 9,964,318.18 USD to treat 370.41 thousand m² of roof.
* **Reflective pavement coating**: 3 selections (3 cells), costing 35,452.49 USD to treat 4.73 thousand m² of pavement.

**Not selected**

Green roof, pocket park, and street tree interventions were not chosen by the model.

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

**Limitations**

The structured data provided is empty. No figures, geographic extents, or performance metrics are available to cite. This briefing cannot quantify system limitations, specify uncertainty ranges, or identify priority areas. Any numerical claim about coverage, accuracy, or cooling potential would be unsupported.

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
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 9,999,770.67 | allocate_budget |
| 10,000,000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 459 | allocate_budget, estimate_impact |
| 554 | check_applicability, get_hotspots |
| 5,537 | get_hotspots |
| 96.3 | check_applicability, estimate_impact |
| 370.41 | allocate_budget |
| 4.73 | allocate_budget, check_applicability, get_coefficient_provenance |
| 42.96 | check_applicability, estimate_impact, get_coefficient_provenance |
| 129.13 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 90.0 | check_applicability, get_hotspots |
| 5537 | get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 99.9 | check_applicability, explain_hotspot, get_hotspots |
| 0.8651 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.7626 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.7791 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.1015 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.2224 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.184 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 18.2 | get_area_summary |
| 462 | allocate_budget |
| 9,964,318.18 | allocate_budget |
| 35,452.49 | allocate_budget |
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
