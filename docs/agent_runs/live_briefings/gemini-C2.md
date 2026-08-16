# Cooling briefing — What can we do in Manhattan for $5M?

*Scope: manhattan · budget $5,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

This analysis prioritizes 7 cells in manhattan for heat mitigation using a budget of 5000000.0 USD, with the optimized strategy selecting 7 cool roof coating interventions at a total cost of 153370.35 USD. The system identifies these locations to achieve an estimated cooling effect between 0.72 and 2.17 degrees Celsius. These recommendations target 85.7 percent of the actionable ceiling across the 37 cells in scope.

## Where the heat is

This analysis identifies 554 total hotspots across the study area. The current scope focuses on 37 hotspots located in manhattan.

**Hotspot Locations**
The system prioritizes specific cells based on their coordinates and index scores. The highest-ranked locations include:
*   **Cell H0019**: Latitude 40.76529, Longitude -73.98152.
*   **Cell H0031**: Latitude 40.76618, Longitude -73.98032.
*   **Cell H0037**: Latitude 40.76442, Longitude -73.98508.
*   **Cell H0108**: Latitude 40.7717, Longitude -73.99327.
*   **Cell H0121**: Latitude 40.76348, Longitude -73.98036.

**Ranking Methodology**
The system scored 5537 cells. Hotspots are defined by a percentile_cut of 90.0. The ranking_basis is the percentile of predicted UHI Index rather than an absolute threshold. Within the identified hotspots, the predicted cooling values range from 1.0111 to 1.02519.

The top-ranked cell, H0019, has a percentile_rank of 99.7 and a predicted_uhi_index of 1.0252. Other high-priority cells such as H0031 and H0037 show percentile_rank values of 99.4 and 99.3 respectively. Additional hotspots were identified in the bronx, totaling 517 locations.

## What can and cannot be changed

This briefing outlines the factors contributing to heat in three priority cells. The system distinguishes between fixed urban form and factors that can be influenced by intervention.

**Cell H0019**
This cell has a predicted_uhi_index of 1.0252 and is in the 99.7 percentile_rank.
*   **Fixed Factors:** The diagnostic_share is 0.4223. Heat is driven by building_height_max_200m (0.00399) and building_count_200m (0.00144). A cooling effect is noted from building_height_mean_200m (-0.0043).
*   **Actionable Factors:** The actionable_share is 0.2019. Interventions could target ndvi_mean_100m (0.00347), building_area_frac_200m (0.00425), and ndvi_std_100m (0.00023).

**Cell H0031**
This cell has a predicted_uhi_index of 1.0234 and is in the 99.4 percentile_rank.
*   **Fixed Factors:** The diagnostic_share is 0.4558. Drivers include building_height_max_200m (0.00498) and dist_to_park_m (0.00188). A cooling effect is noted from elevation_m (-0.00394).
*   **Actionable Factors:** The actionable_share is 0.1957. Interventions could target ndvi_mean_100m (0.00399), building_area_frac_200m (0.00322), and ndbi_mean_100m (0.0005).

**Cell H0037**
This cell has a predicted_uhi_index of 1.0223 and is in the 99.3 percentile_rank.
*   **Fixed Factors:** The diagnostic_share is 0.4225. Drivers include building_height_max_200m (0.00243) and dist_to_park_m (0.00167). A cooling effect is noted from building_height_mean_200m (-0.00475).
*   **Actionable Factors:** The actionable_share is 0.2264. Interventions could target ndvi_mean_100m (0.00453), building_area_frac_200m (0.00317), and ndvi_std_100m (0.00107).

Across these locations, the actionable_share_pct is 18.2. Only the actionable share can be influenced by any intervention; the rest is fixed urban form.

## Recommended allocation

This briefing outlines the optimized heat mitigation strategy for manhattan.

**Recommended Plan**
The system prioritized 7 selections, all of which are Cool roof coating interventions. This plan treats 7 cells at a total_cost_usd of 153370.35. The deployment covers total_units of 5.7 in 1,000 m² of roof. 

Based on the model, this intervention is prioritized for its potential to provide a cooling effect in the range of 0.1 to 0.5 degrees Celsius. This strategy utilizes a portion of the budget_usd of 5000000.0.

**Interventions Not Selected**
The following interventions were not included in this optimized selection:
*   cool_pavement
*   green_roof
*   pocket_park
*   street_trees

This analysis is intended for prioritization and does not represent a prediction of realized temperature changes or field-validated outcomes.

| Intervention | Blocks | Selections | Spend |
|---|---|---|---|
| Cool roof coating | 7 | 7 | $153,370 |

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 0.72 | 1.47 | 2.17 |
| Cooling (UHI Index units) | 0.0104 | 0.0221 | 0.0236 |

85.7% of the funded selections are already limited by how much of the heat is addressable at all.

**Unit caveat.** The conversion between index units and degrees Celsius uses 66.65 degC per index unit, fitted with an R-squared of 0.175. It relates satellite surface temperature to a ground air-temperature index — different physical quantities — and is likely to overstate degrees Celsius. Summed degC across blocks is a prioritisation score, not a city-wide temperature drop.

## What the answer depends on

This briefing outlines the sensitivity of the prioritisation model given a budget of 10000000.0.

The assumption that most affects the prioritisation results is cost_pocket_park_low. Under this scenario, the potential cooling ranges from 87.54 to 158.55. This represents a change of 81.1 in the model's output.

The choice of the most effective intervention is not stable across different scenarios. While the base analysis prioritises cool_roof, other scenarios suggest cool_pavement is more effective. For example, if cost_cool_roof_low is assumed, the cooling ranges from 87.54 to 138.89 and the dominant intervention shifts to cool_pavement. Conversely, under the cost_cool_roof_high scenario, cooling ranges from 61.07 to 87.54.

Other significant factors influencing the prioritisation include:
*   coefficients_high: Cooling ranges from 66.18 to 87.54.
*   cost_street_trees_low: Cooling ranges from 87.54 to 108.87.
*   cost_cool_pavement_low: Cooling ranges from 87.54 to 87.98.

This analysis identifies which assumptions shift the system's priorities; it does not predict specific temperature reductions or guarantee that a hotspot will be addressed.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (97 of 97 numbers traced).

| Value | Produced by |
|---|---|
| 5,000,000 | allocate_budget, estimate_impact |
| 5000000.0 | allocate_budget, estimate_impact |
| 153370.35 | allocate_budget |
| 0.72 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 2.17 | estimate_impact, get_area_summary |
| 85.7 | check_applicability, estimate_impact |
| 37 | get_area_summary, get_hotspots |
| 554 | check_applicability, get_hotspots |
| 40.76529 | get_area_summary, get_hotspots |
| -73.98152 | get_hotspots |
| 40.76618 | get_area_summary, get_hotspots |
| -73.98032 | get_hotspots |
| 40.76442 | get_area_summary, get_hotspots |
| -73.98508 | get_hotspots |
| 40.7717 | get_area_summary, get_hotspots |
| -73.99327 | get_hotspots |
| 40.76348 | get_area_summary, get_hotspots |
| -73.98036 | get_hotspots |
| 5537 | get_hotspots |
| 90.0 | check_applicability, get_hotspots |
| 1.0111 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.02519 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.7 | check_applicability, explain_hotspot, get_hotspots |
| 1.0252 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.4 | explain_hotspot, get_hotspots |
| 99.3 | explain_hotspot, get_hotspots |
| 517 | get_hotspots |
| 0.4223 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00399 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00144 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| -0.0043 | explain_hotspot, get_coefficient_provenance |
| 0.2019 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00347 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00425 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00023 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 1.0234 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.4558 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00498 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00188 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| -0.00394 | explain_hotspot, get_coefficient_provenance |
| 0.1957 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00322 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0005 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 1.0223 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.4225 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00243 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00167 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| -0.00475 | explain_hotspot, get_coefficient_provenance |
| 0.2264 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00453 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00317 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00107 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 18.2 | get_area_summary |
| 5.7 | allocate_budget, get_coefficient_provenance |
| 1,000 | allocate_budget, check_applicability |
| 0.1 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.5 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 153,370 | allocate_budget |
| 1.47 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.0104 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0221 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0236 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 10000000.0 | run_sensitivity |
| 87.54 | run_sensitivity |
| 158.55 | run_sensitivity |
| 81.1 | run_sensitivity |
| 138.89 | run_sensitivity |
| 61.07 | run_sensitivity |
| 66.18 | run_sensitivity |
| 108.87 | run_sensitivity |
| 87.98 | run_sensitivity |
| 58.7 | run_sensitivity |
| -30.2 | run_sensitivity |
| -24.4 | run_sensitivity |

| # | Agent | Tools called |
|---|---|---|
| 1 | data | get_hotspots, get_area_summary |
| 2 | diagnosis | explain_hotspot, explain_hotspot, explain_hotspot |
| 3 | planning | check_applicability, allocate_budget, get_coefficient_provenance, get_coefficient_provenance |
| 4 | impact | estimate_impact, run_sensitivity |
| 5 | report | — |
