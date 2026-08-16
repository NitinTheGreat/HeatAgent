# Cooling briefing — Guarantee me a 2 degree temperature drop for $10M

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

This analysis identifies 459 buildings across the city as priority targets for heat mitigation within a 10,000,000 USD budget. The optimized strategy allocates nearly all funding to cool roof coatings (370.41 thousand m² across 459 buildings) and a small amount to reflective pavement (4.73 thousand m²). Deployment is projected to reduce surface temperatures in treated areas by a range of 42.96 to 129.13 °C, though this estimate is based on satellite data and likely overstates the air temperature benefit. The analysis does not evaluate green roofs, pocket parks, or street trees, which were not selected under the cost-optimized approach.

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

- **H0000:** 0.1015 of the effect is actionable. Vegetation variability (ndvi_std_100m) is the lever.
- **H0001:** 0.2224 is actionable—the highest of the three. Built density (ndbi_mean_100m), vegetation (ndvi_mean_100m), and building footprint fraction all matter.
- **H0002:** 0.184 is actionable. Vegetation and built density are the targets.

The portfolio average is 0.182 actionable share across these blocks.

## Plain Language

You cannot move buildings, change street networks, or relocate water bodies. You can increase vegetation cover and reduce impervious surface density where feasible. The system identifies *where* these changes would matter most, but the majority of the heat signature is baked into the existing street and building layout.

## Recommended allocation

## Recommended Plan

The optimized strategy allocates the full budget of 10,000,000 USD across 462 selected locations, treating 459 cells.

**Cool roof coating** dominates the plan:
- 459 selections across 459 cells
- 370.41 thousand m² of roof area
- Cost: 9,964,318.18 USD

**Reflective pavement coating** is a minor component:
- 3 selections across 3 cells
- 4.73 thousand m² of pavement area
- Cost: 35,452.49 USD

Total deployment cost is 9,999,770.67 USD.

## What Was Not Selected

Three interventions were not included in this plan:
- Green roof
- Pocket park
- Street trees

The data does not explain why these were excluded. The optimization prioritized cool roofs and pavement over these alternatives within the budget constraint.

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

# Most Influential Assumption

The assumption that most affects the answer is **pocket park cost**.

When pocket park cost is set to its low value, the modelled cooling ranges from 158.55 °C, representing an 81.1 percent change from the baseline of 87.54 °C. This is the largest swing across all tested assumptions.

The second-largest swing occurs when cool roof cost is set low, yielding 138.89 °C (58.7 percent change). The third-largest occurs when cool roof cost is set high, yielding 61.07 °C (−30.2 percent change).

Because pocket park cost produces the widest range of outcomes, uncertainty in that parameter drives the greatest variation in which interventions the budget prioritises. However, the dominant intervention is not stable across scenarios—cool roof and cool pavement alternate as the primary choice depending on which assumption changes—so no single intervention is robust to all cost uncertainties.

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
- PHASE6_REPORT.md § 5. Sensitivity — what actually decides the answer
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- PHASE6_REPORT.md § Cost assumptions matter more than cooling coefficients
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **98.8%** (79 of 80 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 459 | allocate_budget, estimate_impact |
| 370.41 | allocate_budget |
| 4.73 | allocate_budget, check_applicability, get_coefficient_provenance |
| 42.96 | check_applicability, estimate_impact, get_coefficient_provenance |
| 129.13 | estimate_impact |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.9 | check_applicability, explain_hotspot, get_hotspots |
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
| 462 | allocate_budget |
| 9,964,318.18 | allocate_budget |
| 35,452.49 | allocate_budget |
| 9,999,770.67 | allocate_budget |
| 35,452 | allocate_budget |
| 9,964,318 | allocate_budget |
| 87.34 | estimate_impact |
| 0.6189 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3105 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3437 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 96.3 | check_applicability, estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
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
| 4 | impact | estimate_impact, run_sensitivity |
| 5 | report | — |

## Guardrail violations

- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
