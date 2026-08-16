# Cooling briefing — How confident are you in the tree canopy numbers?

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The system prioritizes 459 cells for treatment from 554 in-scope cells (scored from 5537 total) under a budget of 10000000.0 USD using an optimized strategy. Modeled estimates indicate surface cooling potential ranging from 42.96 to 129.13 degrees C, though these are unvalidated estimates rather than field measurements. Because the conversion from satellite surface temperature likely overstates actual air-temperature cooling, the realizable air-temperature reduction may be lower than the surface values suggest.

## Where the heat is

**Distribution of hotspots**

The system scored 5,537 cells and flagged 554 as hotspots. Of these, 517 are located in the Bronx and 37 in Manhattan.

**Ranking method**

Hotspots were selected using the 90.0 percentile cut of the predicted Urban Heat Island (UHI) Index. Rankings reflect percentile position within the dataset, not an absolute temperature threshold.

**Predicted heat-intensity range**

UHI Index values for the identified hotspots span 1.01093 to 1.03135.

**Highest-ranked cells**

The top five cells are:

*   **H0000** – UHI Index 1.0313 (100.0 percentile), coordinates 40.81526, -73.92858  
*   **H0001** – UHI Index 1.0312 (100.0 percentile), coordinates 40.81606, -73.9179  
*   **H0002** – UHI Index 1.0312 (100.0 percentile), coordinates 40.82067, -73.92968  
*   **H0003** – UHI Index 1.0297 (99.9 percentile), coordinates 40.85579, -73.92793  
*   **H0004** – UHI Index 1.0293 (99.9 percentile), coordinates 40.85669, -73.92791

## What can and cannot be changed

**Severity**

All three cells rank at the 100.0 percentile. Predicted UHI indices are 1.0313 for H0000, 1.0312 for H0001, and 1.0312 for H0002.

**Fixed urban form – cannot be changed**

The majority of the heat signal is structural. Diagnostic shares are 0.8651 in H0000, 0.7626 in H0001, and 0.7791 in H0002. Locked drivers include:

- **H0000:** mean building height (0.0049), elevation (0.0044), maximum building height (0.00437).  
- **H0001:** distance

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

The structured data set is empty. No coordinates, surface temperatures, albedo readings, cooling estimates, or geographic identifiers are present, so this briefing cannot cite specific heat levels, locate hotspots, or state any numerical ranges for potential cooling. Without input data, the system cannot prioritize interventions, identify target areas, or estimate impacts. Any planning guidance requires the underlying spatial and thermal dataset.

## Grounding

Explanations above are grounded in this project's own documentation:

- PHASE5_REPORT.md § 6. The actionable ceiling — a genuine research result
- PHASE6_REPORT.md § 10. Scope
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 7 tool calls. Numeric fidelity: **100.0%** (61 of 61 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | estimate_impact, run_sensitivity |
| 459 | estimate_impact |
| 554 | get_hotspots |
| 5537 | get_hotspots |
| 10000000.0 | estimate_impact, run_sensitivity |
| 42.96 | estimate_impact |
| 129.13 | estimate_impact |
| 5,537 | get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 90.0 | get_hotspots |
| 1.01093 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.03135 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.0313 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 100.0 | explain_hotspot, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 1.0312 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 1.0297 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 99.9 | explain_hotspot, get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 1.0293 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 0.8651 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.7626 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.7791 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.0049 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.0044 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.00437 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 87.34 | estimate_impact |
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
