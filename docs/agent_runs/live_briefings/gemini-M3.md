# Cooling briefing — Is $25M twice as good as $10M?

*Scope: Bronx and Manhattan · budget $25,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

This analysis prioritizes 552 cells for heat mitigation using an optimized budget of 25000000.0 USD, focusing on the top 90.0 percentile of scored areas. The strategy allocates 24997887.73 USD across 1522 selections, including 531 units of reflective pavement coating, 513 units of cool roof coating, and 478 units of street tree planting. Estimated cooling for this prioritization ranges from 43.41 to 208.46 degrees Celsius in surface temperature impact.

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

This briefing outlines the optimized strategy for the current scope. The plan identifies 1522 selections across 552 cells, with a total cost of 24997887.73 against a budget of 25000000.0.

**Recommended Interventions**

The system prioritizes three intervention types:

*   **Cool roof coating:** 513 selections covering 427.11 units of 1,000 m² of roof. The total cost for this intervention is 11489675.98.
*   **Street tree planting:** 478 selections totaling 2595.57 tree units. The total cost for this intervention is 8565424.76.
*   **Reflective pavement coating:** 531 selections covering 659.02 units of 1,000 m² of pavement. The total cost for this intervention is 4942786.99.

The data does not provide cooling figures for these interventions.

**Interventions Not Selected**

The following intervention types were not included in this optimized plan:
*   green_roof
*   pocket_park

The data does not provide specific reasons or costs for the exclusion of these interventions.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (112 of 112 numbers traced).

| Value | Produced by |
|---|---|
| 25,000,000 | allocate_budget, estimate_impact |
| 552 | allocate_budget, estimate_impact |
| 25000000.0 | allocate_budget, estimate_impact |
| 90.0 | check_applicability, get_hotspots |
| 24997887.73 | allocate_budget |
| 1522 | allocate_budget |
| 531 | allocate_budget, check_applicability |
| 513 | allocate_budget |
| 478 | allocate_budget |
| 43.41 | check_applicability, estimate_impact, get_coefficient_provenance |
| 208.46 | estimate_impact |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 5537 | get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 100.0 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 99.9 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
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
| 427.11 | allocate_budget |
| 1,000 | allocate_budget, check_applicability, get_coefficient_provenance |
| 11489675.98 | allocate_budget |
| 2595.57 | allocate_budget |
| 8565424.76 | allocate_budget |
| 659.02 | allocate_budget |
| 4942786.99 | allocate_budget |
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
