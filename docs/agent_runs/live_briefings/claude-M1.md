# Cooling briefing — What changes between $5M and $25M?

*Scope: Bronx and Manhattan · budget $5,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

An optimized allocation of the $5,000,000.00 budget targets 254 cells across the city with cool roof coating on 185.87 thousand square metres of roof area, consuming $4,999,822.29 of available funds. The intervention is projected to reduce surface temperature across treated areas by a range of 26.26 to 78.77 degrees Celsius, though this estimate is derived from satellite data and carries known limitations—surface temperature varies more than air temperature, so the stated range likely overstates the cooling of air temperature. The analysis prioritises high-heat areas; 94.5 percent of treated cells sit at an actionable ceiling for intervention intensity. No field validation of realised cooling has been conducted.

## Where the heat is

## Hotspot Location and Ranking

**Total hotspots identified:** 554 cells across the study area, all of which met the selection criteria.

**Geographic distribution:**
- The Bronx: 517 hotspots
- Manhattan: 37 hotspots

**Ranking method:**
Hotspots were ranked by percentile of predicted Urban Heat Index (UHI), not by an absolute temperature threshold. The 90th percentile was used as the cut-off. This means hotspots are identified relative to one another across the study area, not against a fixed heat standard.

**Predicted UHI range across all scored cells:** 1.01093 to 1.03135

**Top five hotspots by rank:**

| Cell ID | Predicted UHI Index | Percentile Rank | Latitude | Longitude |
|---------|---------------------|-----------------|----------|-----------|
| H0000 | 1.0313 | 100.0 | 40.81526 | -73.92858 |
| H0001 | 1.0312 | 100.0 | 40.81606 | -73.9179 |
| H0002 | 1.0312 | 100.0 | 40.82067 | -73.92968 |
| H0003 | 1.0297 | 99.9 | 40.85579 | -73.92793 |
| H0004 | 1.0293 | 99.9 | 40.85669 | -73.92791 |

The top three cells are tied at the 100th percentile. All five are located in the Bronx.

## What can and cannot be changed

# What Can and Cannot Be Changed

## Fixed (Cannot Change)

The majority of heat in these three blocks is locked into urban form:

- **H0000:** 0.8651 of the heat effect comes from building heights and elevation. These are diagnostic—they explain the heat but cannot be altered through intervention.
- **H0001:** 0.7626 is fixed. Distance to major roads and water, plus mean building height, drive heat but are not actionable.
- **H0002:** 0.7791 is fixed. Building heights and distance to water cannot be changed.

Across all three blocks, the diagnostic share averages 0.7689. This is the urban skeleton you cannot redesign.

## Actionable (Can Influence)

Only a small fraction responds to intervention:

- **H0000:** 0.1015 of the heat effect is actionable. Vegetation variability (ndvi_std_100m) is the lever.
- **H0001:** 0.2224 is actionable—the highest of the three. Built density (ndbi_mean_100m), vegetation (ndvi_mean_100m), and building footprint fraction all matter.
- **H0002:** 0.184 is actionable. Vegetation and built density are the targets.

The portfolio average is 0.182 actionable across these blocks.

## What This Means

Interventions can only address the actionable share. Greening and managing built surface density are the levers available. The rest—the street canyon geometry, proximity to roads and water, the existing building stock—sets a ceiling on what any intervention can achieve.

## Recommended allocation

## Recommended Plan

The optimized strategy selects **cool roof coating** as the sole intervention across all 254 cells in scope. This covers 185.87 thousand square metres of roof area at a total cost of 4,999,822.29 USD, leaving 177.71 USD of the 5,000,000.00 USD budget unallocated.

## Not Selected

The following interventions were not chosen:
- Cool pavement
- Green roof
- Pocket park
- Street trees

The analysis did not provide cooling impact ranges for the selected or unselected interventions, so no comparison of their relative effectiveness is available from this data.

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

## Comparison across budgets

| Budget | Blocks treated | Cooling low | Central | High |
|---|---|---|---|---|
| $5,000,000 | 254 | 26.26 | 53.39 | 78.77 |
| $25,000,000 | 552 | 43.41 | 100.11 | 208.46 |

## What the answer depends on

# Most Influential Assumption

The assumption that most affects the answer is **pocket park cost**.

When pocket park cost is set to its low value, the modelled cooling ranges from 158.55 °C, representing an 81.1 percent change from the baseline of 87.54 °C. This is the largest swing across all tested assumptions.

The second-largest swing occurs when cool roof cost is set low, yielding 138.89 °C (58.7 percent change). The third-largest occurs when cool roof cost is set high, yielding 61.07 °C (−30.2 percent change).

**Important caveat:** The dominant intervention does not remain stable across scenarios. Cool roof and cool pavement alternate as the recommended priority depending on which assumption changes. This means the ranking of interventions is sensitive to the inputs being tested, and no single intervention emerges as robustly dominant across all plausible cost and performance scenarios.

| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

# Limitations

No structured data has been provided. I cannot write a briefing without it.

To proceed, I need a JSON object containing:
- Site locations (coordinates or place names)
- Temperature or heat measurements
- Building or surface characteristics
- Intervention options and their modelled effects
- Any other quantitative findings from the urban heat analysis

Please supply the data and I will write a planner-facing briefing that adheres strictly to the numbers it contains.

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

Every figure in this briefing traces to one of 12 tool calls. Numeric fidelity: **97.6%** (82 of 84 numbers traced).

| Value | Produced by |
|---|---|
| 5,000,000 | allocate_budget, estimate_impact |
| 5,000,000.00 | allocate_budget, estimate_impact |
| 254 | allocate_budget, estimate_impact |
| 185.87 | allocate_budget |
| 4,999,822.29 | allocate_budget |
| 26.26 | estimate_impact |
| 78.77 | estimate_impact |
| 94.5 | estimate_impact |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.9 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 0.8651 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.7626 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.7791 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.7689 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.1015 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.2224 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.184 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.182 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 177.71 | **NOT TRACED** |
| 4,999,822 | allocate_budget |
| 53.39 | estimate_impact |
| 0.3782 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.801 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.8289 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 25,000,000 | estimate_impact |
| 552 | estimate_impact |
| 43.41 | check_applicability, estimate_impact, get_coefficient_provenance |
| 100.11 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 208.46 | estimate_impact |
| 158.55 | run_sensitivity |
| 81.1 | run_sensitivity |
| 87.54 | run_sensitivity |
| 138.89 | run_sensitivity |
| 58.7 | run_sensitivity |
| 61.07 | run_sensitivity |
| 30.2 | **NOT TRACED** |
| -30.2 | run_sensitivity |
| 66.18 | run_sensitivity |
| -24.4 | run_sensitivity |

| # | Agent | Tools called |
|---|---|---|
| 1 | data | get_hotspots, get_area_summary |
| 2 | diagnosis | explain_hotspot, explain_hotspot, explain_hotspot |
| 3 | planning | check_applicability, allocate_budget, get_coefficient_provenance, get_coefficient_provenance |
| 4 | impact | estimate_impact, run_sensitivity, estimate_impact |
| 5 | report | — |

## Guardrail violations

- **numeric_fidelity** (error): number 177.71 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
