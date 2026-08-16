# Cooling briefing — What should we do with a $5M budget?

*Scope: Bronx and Manhattan · budget $5,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

This analysis prioritizes 254 cells for intervention from a total of 5537 cells scored, utilizing a total_cost_usd of 4999822.29. The optimized strategy focuses exclusively on 185.87 units of Cool roof coating to address areas above the 90.0 percentile cut. This allocation is estimated to provide a cooling_degc range of 26.26 to 78.77 and a cooling_index range of 0.3782 to 0.8289.

## Where the heat is

This analysis identified 554 hotspots across the study area. The majority are located in the Bronx, which contains 517 hotspots, while Manhattan contains 37 hotspots.

The system prioritizes these locations based on a percentile rank of the predicted UHI Index. A total of 5537 cells were scored, and a percentile_cut of 90.0 was applied to define the hotspots. The predicted cooling potential across the identified areas is represented by the range 1.01093 to 1.03135.

The highest-ranked locations include:
*   Cell H0000: Latitude 40.81526, Longitude -73.92858 (Percentile: 100.0)
*   Cell H0001: Latitude 40.81606, Longitude -73.9179 (Percentile: 100.0)
*   Cell H0002: Latitude 40.82067, Longitude -73.92968 (Percentile: 100.0)
*   Cell H0003: Latitude 40.85579, Longitude -73.92793 (Percentile: 99.9)
*   Cell H0004: Latitude 40.85669, Longitude -73.92791 (Percentile: 99.9)

Ranking is based on the relative intensity of the predicted UHI Index rather than an absolute temperature threshold.

## What can and cannot be changed

This briefing outlines the heat drivers for cells H0000, H0001, and H0002, which all show a percentile_rank of 100.0.

**Fixed Constraints**
A significant portion of the heat profile in these blocks is determined by fixed urban form and geography, which cannot be influenced by typical cooling interventions.
*   **H0000:** The diagnostic_share is 0.8651. Primary fixed drivers include building_height_mean_200m (0.0049) and elevation_m (0.0044).
*   **H0001:** The diagnostic_share is 0.7626. Key constraints include dist_to_major_road_m (0.00545) and building_height_mean_200m (0.00512).
*   **H0002:** The diagnostic_share is 0.7791. Fixed drivers are led by building_height_mean_200m (0.00472) and dist_to_water_m (0.00443).

**Actionable Opportunities**
The system identifies specific shares of the heat index that are susceptible to intervention.
*   **H0000:** The actionable_share is 0.1015. The most significant modifiable driver is ndvi_std_100m (0.00228).
*   **H0001:** The actionable_share is 0.2224. Interventions targeting ndbi_mean_100m (0.0028) and ndvi_mean_100m (0.00273) are prioritized.
*   **H0002:** The actionable_share is 0.184. Modifiable factors include ndvi_mean_100m (0.00279) and building_area_frac_200m (0.00129).

Across these locations, the actionable_share_pct is 18.2. Only these identified shares can be influenced; the remaining diagnostic_share values represent fixed environmental and structural factors.

## Recommended allocation

This briefing outlines the optimized cooling strategy based on the provided analysis.

**Recommended Plan**
The system recommends 254 selections, all of which are for Cool roof coating. This intervention covers 254 cells, totaling 185.87 units of 1,000 m² of roof. The total cost for this plan is 4,999,822.29 USD, which falls within the budget of 5,000,000.0 USD.

**Interventions Not Selected**
The following interventions were not included in this optimized plan:
*   cool_pavement
*   green_roof
*   pocket_park
*   street_trees

This strategy prioritizes specific locations for cool roof application; it does not predict realized cooling outcomes or the elimination of heat risks.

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

This briefing outlines how different cost and coefficient assumptions change the prioritisation of heat interventions for a budget of 10000000.0.

The most influential assumption in this analysis is cost_pocket_park_low. When this assumption is applied, the prioritised cooling ranges from 87.54 to 158.55. This represents a change of 81.1.

The system does not identify a single dominant intervention across all scenarios, as the value for dominant_intervention_stable is false. The interventions that appear most frequently as the top priority are cool_pavement and cool_roof.

Other significant shifts in prioritisation include:
*   **cost_cool_roof_low**: Cooling ranges from 87.54 to 138.89, a change of 58.7. Under these conditions, cool_pavement is the dominant intervention.
*   **cost_cool_roof_high**: Cooling ranges from 61.07 to 87.54, a change of -30.2.
*   **coefficients_high**: Cooling ranges from 66.18 to 87.54, a change of -24.4.
*   **cost_street_trees_low**: Cooling ranges from 87.54 to 108.87, a change of 24.4.
*   **cost_cool_pavement_low**: Cooling ranges from 87.54 to 87.98, a change of 0.5.

These figures are used to prioritise locations and interventions; they do not represent a prediction of realised temperature reduction.

| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

This urban heat analysis system is a prioritisation tool, not a predictive model. It identifies areas for potential intervention but does not guarantee specific cooling outcomes or the elimination of hotspots.

The following limitations apply to the current data:

*   **No Field Validation:** The data provided has not been verified through on-site measurements.
*   **Cooling Estimates:** All cooling figures are expressed as ranges to reflect uncertainty; the system cannot provide a single, definitive temperature reduction value.
*   **Albedo Constraints:** Recommendations for cool roofs are not based on measured albedo or reflectivity, as these values are confounded by building shadows in the current imagery.
*   **No Realised Outcomes:** The system does not predict the final impact of any deployed cooling strategy.

Because the provided dataset contains no numerical values, no specific coordinates, temperature ranges, or budget figures can be included in this briefing.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (96 of 96 numbers traced).

| Value | Produced by |
|---|---|
| 5,000,000 | allocate_budget, estimate_impact |
| 254 | allocate_budget, estimate_impact |
| 5537 | get_hotspots |
| 4999822.29 | allocate_budget |
| 185.87 | allocate_budget |
| 90.0 | check_applicability, get_hotspots |
| 26.26 | estimate_impact |
| 78.77 | estimate_impact |
| 0.3782 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.8289 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 99.9 | check_applicability, explain_hotspot, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 0.8651 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.0049 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0044 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.7626 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.00545 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00512 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.7791 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.00472 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00443 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.1015 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00228 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.2224 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0028 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00273 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.184 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00279 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00129 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 18.2 | get_area_summary |
| 1,000 | allocate_budget, check_applicability |
| 4,999,822.29 | allocate_budget |
| 5,000,000.0 | allocate_budget, estimate_impact |
| 4,999,822 | allocate_budget |
| 53.39 | estimate_impact |
| 0.801 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 94.5 | estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 10000000.0 | run_sensitivity |
| 87.54 | run_sensitivity |
| 158.55 | run_sensitivity |
| 81.1 | run_sensitivity |
| 138.89 | run_sensitivity |
| 58.7 | run_sensitivity |
| 61.07 | run_sensitivity |
| -30.2 | run_sensitivity |
| 66.18 | run_sensitivity |
| -24.4 | run_sensitivity |
| 108.87 | run_sensitivity |
| 24.4 | run_sensitivity |
| 87.98 | run_sensitivity |
| 0.5 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |

| # | Agent | Tools called |
|---|---|---|
| 1 | data | get_hotspots, get_area_summary |
| 2 | diagnosis | explain_hotspot, explain_hotspot, explain_hotspot |
| 3 | planning | check_applicability, allocate_budget, get_coefficient_provenance, get_coefficient_provenance |
| 4 | impact | estimate_impact, run_sensitivity |
| 5 | report | — |
