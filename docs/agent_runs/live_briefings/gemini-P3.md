# Cooling briefing — Why is the Bronx so much worse than Manhattan?

*Scope: bronx · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

This analysis prioritizes 517 cells in the bronx based on a 90.0 percentile cut of heat risk scores. Under an optimized strategy with a budget_usd of 10000000.0, the system identifies 444 cells for treatment to achieve an estimated cooling impact between 41.5 and 124.75 degC. These figures represent surface temperature estimates rather than air temperature measurements, with 96.4 pct_at_actionable_ceiling for the selected locations.

## Where the heat is

This analysis identifies 554 total hotspots, with 517 located in the bronx and 37 in manhattan. The system evaluated 5537 cells_scored to prioritise locations for intervention.

Hotspots are ranked based on the percentile of predicted UHI Index rather than an absolute threshold. The analysis uses a percentile_cut of 90.0 to define the hotspots in scope. The predicted cooling potential for these areas is represented by the range 1.01093 to 1.03135.

The highest-priority cells are:
*   **H0000**: Located at 40.81526, -73.92858 with a percentile_rank of 100.0 and a predicted_uhi_index of 1.0313.
*   **H0001**: Located at 40.81606, -73.9179 with a percentile_rank of 100.0 and a predicted_uhi_index of 1.0312.
*   **H0002**: Located at 40.82067, -73.92968 with a percentile_rank of 100.0 and a predicted_uhi_index of 1.0312.
*   **H0003**: Located at 40.85579, -73.92793 with a percentile_rank of 99.9 and a predicted_uhi_index of 1.0297.
*   **H0004**: Located at 40.85669, -73.92791 with a percentile_rank of 99.9 and a predicted_uhi_index of 1.0293.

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

- PHASE5_REPORT.md § 6. The actionable ceiling — a genuine research result
- PHASE6_REPORT.md § 10. Scope
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 7 tool calls. Numeric fidelity: **100.0%** (90 of 90 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | estimate_impact, run_sensitivity |
| 517 | get_area_summary, get_hotspots |
| 90.0 | get_hotspots |
| 10000000.0 | estimate_impact, run_sensitivity |
| 444 | estimate_impact |
| 41.5 | estimate_impact |
| 124.75 | estimate_impact |
| 96.4 | estimate_impact |
| 554 | get_hotspots |
| 37 | get_hotspots |
| 5537 | get_hotspots |
| 1.01093 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.03135 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 100.0 | explain_hotspot, get_hotspots |
| 1.0313 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 1.0312 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 99.9 | explain_hotspot, get_hotspots |
| 1.0297 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 1.0293 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.8651 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.0049 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.0044 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.7626 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.00545 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00512 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.7791 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.00472 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00443 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.1015 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00228 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.2224 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.0028 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00273 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.184 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00279 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00129 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 18.2 | get_area_summary |
| 84.38 | estimate_impact |
| 0.5979 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.266 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.2977 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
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
| 0.5 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |

| # | Agent | Tools called |
|---|---|---|
| 1 | data | get_hotspots, get_area_summary |
| 2 | diagnosis | explain_hotspot, explain_hotspot, explain_hotspot |
| 3 | impact | estimate_impact, run_sensitivity |
| 4 | report | — |
