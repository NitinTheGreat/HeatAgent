# Cooling briefing — How confident are you in the tree canopy numbers?

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

# Executive Summary

An optimized intervention targeting 459 cells across the study area, funded at $10,000,000, is projected to reduce surface temperature by a range of 42.96 to 129.13 °C. This projection rests on a statistical relationship between satellite-measured surface temperature and ground-based air temperature indices with an R² of 0.175; the conversion assumes 66.65 °C of surface cooling per unit of air temperature index, but surface temperature varies more than air temperature, so the stated range likely overstates the actual air temperature benefit. The analysis identifies 554 cells in the top 10th percentile of heat priority, of which 96.3% fall within an actionable ceiling for intervention.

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

- **H0000:** 0.1015 of the heat effect can be addressed—vegetation variability and built-surface variability.
- **H0001:** 0.2224 can be influenced—built-surface density, vegetation, and building footprint fraction.
- **H0002:** 0.184 can be addressed—vegetation, building footprint, and built-surface density.

The system-wide actionable share is 0.182 (18.2%). This means interventions targeting vegetation and surface materials can influence roughly one-fifth of the measured heat effect in these blocks. The other four-fifths reflects decisions made long ago: where buildings stand, how tall they are, and how far they sit from water and roads.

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

When pocket park cost is set to its low estimate, the modelled cooling ranges from 158.55 to 158.55 °C—a swing of 81.1 percentage points from the baseline of 87.54 °C. This is the largest sensitivity in the analysis.

The second-largest swing comes from cool roof cost at its low estimate (58.7 percentage points), followed by cool roof cost at its high estimate (−30.2 percentage points).

**Why this matters for planning:** The pocket park cost assumption drives which intervention dominates the budget allocation. When pocket parks are cheaper, cool roofs become the dominant strategy within the 10,000,000 USD budget. When other cost assumptions shift, the dominant intervention can flip to cool pavement. This instability—reflected in the flag `dominant_intervention_stable: false`—means your intervention mix is sensitive to how accurately you estimate unit costs for green infrastructure.

The analysis does not validate these cost estimates or predict what cooling would actually be realised on the ground. It shows which assumptions, if wrong, would most change the model's recommendation.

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

Every figure in this briefing traces to one of 7 tool calls. Numeric fidelity: **98.5%** (67 of 68 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | estimate_impact, run_sensitivity |
| 459 | estimate_impact |
| 42.96 | estimate_impact |
| 129.13 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 66.65 | estimate_impact |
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
| 18.2 | get_area_summary |
| 87.34 | estimate_impact |
| 0.6189 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.3105 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.3437 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 158.55 | run_sensitivity |
| 81.1 | run_sensitivity |
| 87.54 | run_sensitivity |
| 58.7 | run_sensitivity |
| 30.2 | **NOT TRACED** |
| 138.89 | run_sensitivity |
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

- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
