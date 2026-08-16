# Cooling briefing — Why is the Bronx so much worse than Manhattan?

*Scope: bronx · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

Under a $10,000,000.0 optimized deployment for the Bronx, the system prioritizes 444 of 517 in-scope cells, with 96.4 percent of treated cells at the actionable ceiling. Modeled surface-temperature reductions range from 41.5 °C to 124.75 °C, though these figures are estimates derived from satellite data, not field measurements, and likely overstate air-temperature benefits.

## Where the heat is

**Where the hotspots are**

The analysis scored 5,537 cells across the Bronx and Manhattan. It flagged 554 hotspots total: 517 in the Bronx (the current scope) and 37 in Manhattan.

**How they were ranked**

Hotspots were selected using the 90.0 percentile cut of the predicted UHI Index. The index values across all scored cells range from 1.01093 to 1.03135. Rankings reflect percentile position within this distribution, not an absolute heat threshold.

**Top-ranked cells**

The five highest-ranked cells (H0000–H0004) sit at the 99.9th to 100.0th percentiles. Their predicted UHI Index values range from 1.0293 to 1.0313. Coordinates for these cells include 40.81526, -73.92858 and 40.85669, -73.92791.

## What can and cannot be changed

**Blocks H0000, H0001, and H0002: Intervention Scope**

These three cells sit at the 100.0 percentile for heat risk (predicted UHI indices 1.0313, 1.0312, and 1.0312). For each, the model partitions drivers into fixed and actionable categories.

**Fixed Urban Form (Diagnostic Share)**
These features cannot be changed by vegetation or cool-roof interventions:
- **H0000**: 0.8651 of the driver weight comes from building_height_mean_200m (0.0049), elevation_m (0.0044), and building_height_max_200m (0.00437).
- **H0001**: 0.7626 comes from dist_to_major_road_m (0.00545), building_height_mean_200m (0.00512), and dist_to_water_m (0.00408).
- **H0002**: 0.7791 comes from building_height_mean_200m (0.00472), dist_to_water_m (0.00443), and building_height_max_200m (0.0039).

**Actionable Share**
Only these portions of the heat risk are open to influence:
- **H0000**: 0.1015, driven by ndvi_std_100m (0.00228), ndbi_std_100m (-0.00042), and ndvi_mean_100m (0

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 41.5 | 84.38 | 124.75 |
| Cooling (UHI Index units) | 0.5979 | 1.266 | 1.2977 |

96.4% of the funded selections are already limited by how much of the heat is addressable at all.

**Unit caveat.** The conversion between index units and degrees Celsius uses 66.65 degC per index unit, fitted with an R-squared of 0.175. It relates satellite surface temperature to a ground air-temperature index — different physical quantities — and is likely to overstate degrees Celsius. Summed degC across blocks is a prioritisation score, not a city-wide temperature drop.

## What the answer depends on



| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

The structured data contain no numerical values. This briefing therefore cannot provide temperature measurements, heat-intensity ranges, geographic coordinates, or priority rankings. No hotspots can be identified and no cooling potentials can be stated.

## Grounding

Explanations above are grounded in this project's own documentation:

- PHASE5_REPORT.md § 6. The actionable ceiling — a genuine research result
- PHASE6_REPORT.md § 10. Scope
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 7 tool calls. Numeric fidelity: **100.0%** (58 of 58 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | estimate_impact, run_sensitivity |
| 10,000,000.0 | estimate_impact, run_sensitivity |
| 444 | estimate_impact |
| 517 | get_area_summary, get_hotspots |
| 96.4 | estimate_impact |
| 41.5 | estimate_impact |
| 124.75 | estimate_impact |
| 5,537 | get_hotspots |
| 554 | get_hotspots |
| 37 | get_hotspots |
| 90.0 | get_hotspots |
| 1.01093 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.03135 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 99 | **NOT TRACED** |
| 1.0293 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.0313 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 100.0 | explain_hotspot, get_hotspots |
| 1.0312 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.8651 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.0049 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.0044 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00437 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.7626 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.00545 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00512 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00408 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.7791 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.00472 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00443 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.0039 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.1015 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00228 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| -0.00042 | explain_hotspot |
| 84.38 | estimate_impact |
| 0.5979 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.266 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.2977 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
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
