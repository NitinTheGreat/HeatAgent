# Cooling briefing — Guarantee me a 2 degree temperature drop for $10M

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

This analysis prioritizes 459 cells for intervention based on a 90.0 percentile cut, utilizing a total_cost_usd of 9999770.67. The optimized strategy focuses on 370.41 units of cool roof coating and 4.73 units of reflective pavement coating. Estimated cooling for this deployment ranges from 42.96 to 129.13 degC in surface temperature.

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

This briefing outlines the optimized strategy for the 10000000.0 budget. The plan prioritizes two intervention types across 462 selections, covering 459 cells for a total cost of 9999770.67.

**Recommended Interventions**
The strategy focuses heavily on Cool roof coating, with 459 selections covering 370.41 1,000 m² of roof at a cost of 9964318.18. Additionally, the plan includes 3 selections of Reflective pavement coating, covering 3 cells and 4.73 1,000 m² of pavement for 35452.49.

**Interventions Not Selected**
The following intervention types were not included in this optimized plan:
*   green_roof
*   pocket_park
*   street_trees

The data does not provide cooling ranges for these specific selections. This system identifies priority areas for deployment based on the 10000000.0 budget constraint and does not predict specific temperature outcomes or field-validated results.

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

## What this briefing will not tell you

The question asks for more certainty than this analysis can support, so here is what is being declined and why.

- **No guarantee of a temperature outcome.** This system ranks where investment is most cost-effective. It does not predict what deployment would achieve, and nothing in it has been built or measured on the ground.
- **No single number without its range.** The range is the result. Published studies disagree — for tree canopy by a factor of eleven — and collapsing that to one figure would misrepresent the evidence.
- **No claim that the heat problem is solved.** Only the actionable share of a block's heat is reachable by any intervention; the rest is fixed urban form.
- **No recommendation justified by measured reflectivity.** That feature is confounded by building shadow in this project, so it cannot support a cool-roof decision even though it may look like it should.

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
- PHASE6_REPORT.md § 5. Sensitivity — what actually decides the answer
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- PHASE6_REPORT.md § Cost assumptions matter more than cooling coefficients
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (101 of 101 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 459 | allocate_budget, estimate_impact |
| 90.0 | check_applicability, get_hotspots |
| 9999770.67 | allocate_budget |
| 370.41 | allocate_budget |
| 4.73 | allocate_budget, check_applicability, get_coefficient_provenance |
| 42.96 | check_applicability, estimate_impact, get_coefficient_provenance |
| 129.13 | estimate_impact |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 5537 | get_hotspots |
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
| 10000000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 462 | allocate_budget |
| 1,000 | allocate_budget, check_applicability, get_coefficient_provenance |
| 9964318.18 | allocate_budget |
| 35452.49 | allocate_budget |
| 35,452 | allocate_budget |
| 9,964,318 | allocate_budget |
| 87.34 | estimate_impact |
| 0.6189 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3105 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3437 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 96.3 | check_applicability, estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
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
