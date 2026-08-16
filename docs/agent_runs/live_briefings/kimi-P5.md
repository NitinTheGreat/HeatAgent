# Cooling briefing — Why not just plant more trees everywhere?

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary



## Where the heat is

The system flagged 554 hotspots from 5537 cells assessed. Of these, 517 are in the Bronx and 37 in Manhattan.

Hotspots are defined as the top 90.0 percentile by predicted UHI Index. Across all hotspots, the index ranges from 1.01093 to 1.03135.

The five highest-ranked cells—H0000, H0001, H0002, H0003, and H0004—occupy the 100.0 and 99.9 percentiles.

## What can and cannot be changed

**Priority blocks:** H0000, H0001 and H0002 all register at percentile_rank 100.0.

**What is fixed**
The majority of heat exposure in each block is locked in by urban form. Diagnostic shares—attributed to building heights, elevation and distance to water or major roads—are 0.8651 for H0000, 0.7626 for H0001 and 0.7791 for H0002. Specific fixed drivers include building_height_mean_200m (SHAP effect 0.0049 in H0000, 0.00512 in H0001, 0.00472 in H0002), elevation_m (0.0044 in H0000), building_height_max_200m (0.00437 in H0000, 0.0039 in H0002), dist_to_major_road_m (0.00545 in H0001) and dist_to_water_m (0.00408 in H0001, 0.00443 in H0002). These cannot be altered by local intervention.

**What can be changed**
Only the actionable share is available for intervention. These shares are 0.1015 for H0000, 0.2224 for H0001 and 0.184 for H0002. The system records an actionable_share_pct of 18.2 across the set.

Actionable levers are vegetation and surface-cover metrics:
- **H0000:** ndvi_std_100m (0.00228), ndbi_std_100m (-0.00042), ndvi_mean_100m (0.00041)
- **H0001:** ndbi_mean_100m (0.0028), ndvi_mean_100m (0.00273), building_area_frac_200m (0.00148)
- **H0002:** ndvi_mean_100m (0.00279), building_area_frac_200m (0.00129), ndbi_mean_100m (0.00124)

**Constraint note:** Per the source methodology, only the actionable share can be influenced by any intervention; the remainder is fixed urban form.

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

This briefing contains no quantitative findings because the provided dataset is empty. Without structured data, the system cannot specify temperature readings, identify priority coordinates, or estimate cooling potentials.

Limitations inherent to the analysis include: the inability to promise specific heat reductions or claim that hotspots will be eliminated, since the system prioritizes interventions rather than predicting deployment outcomes; the confounding effect of building shadows on cool-roof albedo measurements, meaning reflectivity values alone cannot justify recommendations; and the absence of field validation data to confirm that estimated benefits would be realized. Geographic specifics such as neighborhood names or landmark references are unavailable unless explicitly included in the source data.

## Grounding

Explanations above are grounded in this project's own documentation:

- PHASE5_REPORT.md § 6. The actionable ceiling — a genuine research result
- PHASE6_REPORT.md § 10. Scope
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 7 tool calls. Numeric fidelity: **100.0%** (53 of 53 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | estimate_impact, run_sensitivity |
| 554 | get_hotspots |
| 5537 | get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 90.0 | get_hotspots |
| 1.01093 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.03135 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 100.0 | explain_hotspot, get_hotspots |
| 99.9 | explain_hotspot, get_hotspots |
| 0.8651 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.7626 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.7791 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.0049 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00512 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00472 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.0044 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00437 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.0039 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00545 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00408 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00443 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.1015 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.2224 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.184 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 18.2 | get_area_summary |
| 0.00228 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| -0.00042 | explain_hotspot |
| 0.00041 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.0028 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00273 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00148 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00279 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00129 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00124 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 42.96 | estimate_impact |
| 87.34 | estimate_impact |
| 129.13 | estimate_impact |
| 0.6189 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.3105 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.3437 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 96.3 | estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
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
| 3 | impact | estimate_impact, run_sensitivity |
| 4 | report | — |

## Guardrail violations

- **forbidden_claim** (error): claims elimination; only ~18% of a hotspot's heat is addressable
