# Cooling briefing — Show me the hottest blocks in the Bronx

*Scope: bronx · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

This analysis prioritizes 444 cells in the bronx for heat mitigation using a total_cost_usd of 9614078.49. The optimized strategy selects 444 instances of Cool roof coating and 3 instances of Reflective pavement coating to address areas above the 90.0 percentile cut. This allocation is estimated to provide a cooling_degc_low of 41.5 to a cooling_degc_high of 124.75 across the treated locations.

## Where the heat is

This briefing summarizes the identification of 554 total hotspots, with 517 located in the bronx and 37 in manhattan. The analysis focused on an in_scope count of 517 hotspots within the bronx.

**Hotspot Ranking**
The system prioritized locations based on the percentile of predicted UHI Index rather than an absolute temperature threshold. Out of 5537 cells_scored, hotspots were identified using a percentile_cut of 90.0. The predicted cooling effect for these areas is represented by the range 1.01093 to 1.03135.

**Top Priority Locations**
The highest-ranked cells are identified by their coordinates and index scores:
*   **H0000**: Latitude 40.81526, Longitude -73.92858 (percentile_rank 100.0; index 1.0313)
*   **H0001**: Latitude 40.81606, Longitude -73.9179 (percentile_rank 100.0; index 1.0312)
*   **H0002**: Latitude 40.82067, Longitude -73.92968 (percentile_rank 100.0; index 1.0312)
*   **H0003**: Latitude 40.85579, Longitude -73.92793 (percentile_rank 99.9; index 1.0297)
*   **H0004**: Latitude 40.85669, Longitude -73.92791 (percentile_rank 99.9; index 1.0293)

This data is intended to assist in prioritizing interventions; it does not predict specific thermal outcomes or the elimination of heat conditions.

## What can and cannot be changed

This briefing outlines the heat drivers for cells H0000, H0001, and H0002, which all show a percentile_rank of 100.0.

**Fixed Constraints**
A significant portion of the heat profile in these blocks is determined by fixed urban form and geography, which cannot be influenced by typical cooling interventions.
*   **H0000:** The diagnostic_share is 0.8651. Primary fixed drivers include building_height_mean_200m (0.0049) and elevation_m (0.0044).
*   **H0001:** The diagnostic_share is 0.7626. Key constraints include dist_to_major_road_m (0.00545) and building_height_mean_200m (0.00512).
*   **H0002:** The diagnostic_share is 0.7791. Fixed drivers are dominated by building_height_mean_200m (0.00472) and dist_to_water_m (0.00443).

**Actionable Opportunities**
Interventions can only influence the actionable_share of the heat index.
*   **H0000:** The actionable_share is 0.1015. The most significant adjustable factor is ndvi_std_100m (0.00228).
*   **H0001:** The actionable_share is 0.2224. Drivers that can be addressed include ndbi_mean_100m (0.0028) and ndvi_mean_100m (0.00273).
*   **H0002:** The actionable_share is 0.184. Efforts here would relate to ndvi_mean_100m (0.00279) and building_area_frac_200m (0.00129).

Across the analyzed area, the actionable_share_pct is 18.2. This system prioritizes these locations based on these factors; it does not predict specific cooling outcomes or the elimination of hotspots.

## Recommended allocation

This briefing outlines the optimized cooling strategy for the bronx. The plan prioritizes 447 selections across 444 cells, with a total cost of 9,614,078.49 against a budget of 10,000,000.0.

**Recommended Interventions**
The strategy focuses primarily on cool roof coating, with 444 selections covering 356.07 units of 1,000 m² of roof. The cost for this intervention is 9,578,626.0. Additionally, the plan includes 3 selections of reflective pavement coating, covering 3 cells and 4.73 units of 1,000 m² of pavement at a cost of 35,452.49.

**Interventions Not Selected**
The following interventions were not included in this optimized plan:
*   green_roof
*   pocket_park
*   street_trees

The data does not provide specific cooling figures for these interventions. This system identifies priority areas for deployment based on the provided budget and does not predict specific temperature outcomes or the elimination of heat risks.

| Intervention | Blocks | Selections | Spend |
|---|---|---|---|
| Reflective pavement coating | 3 | 3 | $35,452 |
| Cool roof coating | 444 | 444 | $9,578,626 |

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 41.5 | 84.38 | 124.75 |
| Cooling (UHI Index units) | 0.5979 | 1.266 | 1.2977 |

96.4% of the funded selections are already limited by how much of the heat is addressable at all.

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
*   **Cooling Estimates:** All cooling figures are expressed as a range of potential values. The system cannot provide a single, definitive temperature reduction figure.
*   **Albedo Constraints:** Recommendations for cool roofs are not based on measured albedo or reflectivity data, as these values are confounded by building shadows in the current model.
*   **No Realised Outcomes:** The system does not predict the final impact of any deployed cooling strategy.

Because the provided dataset contains no numerical values, specific coordinates, or geographic identifiers, no quantitative assessment or location-based prioritisation can be performed at this time.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (105 of 105 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 444 | allocate_budget, estimate_impact |
| 9614078.49 | allocate_budget |
| 90.0 | check_applicability, get_hotspots |
| 41.5 | estimate_impact |
| 124.75 | estimate_impact |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_hotspots |
| 5537 | get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 99.9 | check_applicability, explain_hotspot, get_hotspots |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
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
| 447 | allocate_budget |
| 9,614,078.49 | allocate_budget |
| 10,000,000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 356.07 | allocate_budget |
| 1,000 | allocate_budget, check_applicability, get_coefficient_provenance |
| 9,578,626.0 | allocate_budget |
| 4.73 | allocate_budget, check_applicability, get_coefficient_provenance |
| 35,452.49 | allocate_budget |
| 35,452 | allocate_budget |
| 9,578,626 | allocate_budget |
| 84.38 | estimate_impact |
| 0.5979 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.266 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.2977 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 96.4 | check_applicability, estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 10000000.0 | allocate_budget, estimate_impact, run_sensitivity |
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
