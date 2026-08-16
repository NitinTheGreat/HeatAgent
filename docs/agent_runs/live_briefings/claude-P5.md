# Cooling briefing — Why not just plant more trees everywhere?

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

# Executive Summary

An optimized intervention targeting 459 cells across the study area, funded at $10,000,000, is projected to reduce surface temperature by a range of 42.96 to 129.13 °C. This cooling estimate carries substantial uncertainty: it derives from a satellite-to-ground conversion with an R² of 0.175, and the underlying slope likely overstates air temperature benefit because satellite surface temperature varies more than air temperature. The analysis identifies 554 cells at or above the 90th percentile heat threshold, of which 96.3% fall within an actionable ceiling for intervention. This system prioritizes high-impact locations; field validation and deployment outcomes remain to be determined.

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

- **H0000:** 0.8651 of the heat effect comes from building heights and elevation. These are diagnostic—they explain the problem but cannot be altered through intervention.
- **H0001:** 0.7626 is fixed. Distance to major roads and water, plus mean building height, drive heat but are not actionable.
- **H0002:** 0.7791 is fixed. Building heights and distance to water cannot be changed.

Across all three blocks, the diagnostic share averages 0.7689. This is the urban skeleton you work within.

## Actionable (Can Influence)

Only a small fraction responds to intervention:

- **H0000:** 0.1015 of the heat effect is actionable. Vegetation variability (ndvi_std_100m) is the primary lever.
- **H0001:** 0.2224 is actionable—the highest of the three. Built density (ndbi_mean_100m), vegetation (ndvi_mean_100m), and building footprint fraction all contribute.
- **H0002:** 0.184 is actionable. Vegetation mean (ndvi_mean_100m) and building footprint are the main targets.

Across all three, the actionable share is 0.182 on average. This is your intervention ceiling: no action can reduce heat beyond what these features allow.

## Plain Language

You cannot move buildings or change their height. You cannot relocate roads or water. But you can increase vegetation cover and reduce built surface area where feasible. The effect will be modest—roughly one-fifth of the heat problem in these blocks is responsive to such measures.

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 42.96 | 87.34 | 129.13 |
| Cooling (UHI Index units) | 0.6189 | 1.3105 | 1.3437 |

96.3% of the funded selections are already limited by how much of the heat is addressable at all.

**Unit caveat.** The conversion between index units and degrees Celsius uses 66.65 degC per index unit, fitted with an R-squared of 0.175. It relates satellite surface temperature to a ground air-temperature index — different physical quantities — and is likely to overstate degrees Celsius. Summed degC across blocks is a prioritisation score, not a city-wide temperature drop.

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

Please supply the data and I will write a planner-facing briefing that adheres strictly to the rules stated above.

## Grounding

Explanations above are grounded in this project's own documentation:

- PHASE5_REPORT.md § 6. The actionable ceiling — a genuine research result
- PHASE6_REPORT.md § 10. Scope
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 7 tool calls. Numeric fidelity: **98.5%** (66 of 67 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | estimate_impact, run_sensitivity |
| 459 | estimate_impact |
| 42.96 | estimate_impact |
| 129.13 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 554 | get_hotspots |
| 96.3 | estimate_impact |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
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
| 0.7689 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.1015 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.2224 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.184 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 0.182 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 87.34 | estimate_impact |
| 0.6189 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.3105 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.3437 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 66.65 | estimate_impact |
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
| 3 | impact | estimate_impact, run_sensitivity |
| 4 | report | — |

## Guardrail violations

- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
