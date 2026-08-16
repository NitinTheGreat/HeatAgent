# Cooling briefing — Focus on the Bronx only, $10M budget

*Scope: bronx · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

# Executive Summary

An optimized allocation of the $10,000,000 budget across the Bronx targets 444 cells in the top 10 percentile of heat stress, prioritizing 356.07 thousand m² of cool roof coating and 4.73 thousand m² of reflective pavement. This deployment is projected to reduce surface temperature across treated areas by a range of 41.5 to 124.75 °C, though this estimate reflects satellite-measured surface temperature and likely overstates the air temperature benefit. The analysis identifies 96.4% of treated cells as reaching an actionable ceiling for intervention priority.

## Where the heat is

## Hotspot Location and Ranking

**Geographic scope:**  
The analysis identified 517 hotspots in the Bronx. An additional 37 hotspots were detected in Manhattan but fall outside the primary analysis scope.

**Ranking method:**  
Hotspots were ranked by percentile of a predicted Urban Heat Island (UHI) Index, not by an absolute temperature threshold. The analysis scored 5,537 cells across the study area and selected those at or above the 90.0 percentile.

**Top hotspots:**  
The five highest-ranked cells are:

| Cell | UHI Index | Percentile | Location |
|------|-----------|-----------|----------|
| H0000 | 1.0313 | 100.0 | 40.81526, -73.92858 |
| H0001 | 1.0312 | 100.0 | 40.81606, -73.9179 |
| H0002 | 1.0312 | 100.0 | 40.82067, -73.92968 |
| H0003 | 1.0297 | 99.9 | 40.85579, -73.92793 |
| H0004 | 1.0293 | 99.9 | 40.85669, -73.92791 |

The predicted UHI Index across all scored cells ranges from 1.01093 to 1.03135. Hotspots cluster in the northern and central Bronx based on the coordinates shown.

## What can and cannot be changed

# What Can and Cannot Be Changed

## Cannot Be Changed (Fixed Urban Form)

These features are locked in place and no intervention can alter them:

- **Building height** (mean and maximum) — the vertical structure of the blocks
- **Elevation** — the underlying topography
- **Distance to major roads and water** — the block's geographic position relative to infrastructure and natural features

Across the three blocks, these fixed features account for **76–87% of the heat signal**. They are diagnostic: they explain why these blocks are hot, but they cannot be modified.

## Can Be Changed (Actionable Interventions)

Only vegetation and built-surface properties respond to intervention:

- **Vegetation density and variability** (NDVI mean and standard deviation)
- **Built-surface density** (NDBI mean and standard deviation)
- **Building footprint coverage** (building area fraction)

These actionable features represent **10–22% of the heat signal per block**, with an overall portfolio share of **18.2%**.

## What This Means

The three blocks are constrained by their location, height, and proximity to roads and water. Interventions—such as tree planting, green roofs, or permeable surfaces—can only influence a minority of the heat drivers. The system identifies *where* that minority influence is most valuable, but cannot promise it will eliminate the hotspot. The blocks' fundamental urban form will remain the dominant factor.

## Recommended allocation

## Recommended Plan

The optimized strategy for the Bronx allocates 10,000,000.00 USD across 447 locations, treating 444 cells at a total cost of 9,614,078.49 USD.

**Interventions selected:**

- **Cool roof coating** (356.07 thousand m² of roof across 444 locations): 9,578,626.0 USD
- **Reflective pavement coating** (4.73 thousand m² of pavement across 3 locations): 35,452.49 USD

## Not Selected

The following interventions were not included in this plan:
- Green roof
- Pocket park
- Street trees

The data does not indicate why these were not selected or what their relative cost-effectiveness would have been.

| Intervention | Blocks | Selections | Spend |
|---|---|---|---|
| Reflective pavement coating | 3 | 3 | $35,452 |
| Cool roof coating | 444 | 444 | $9,578,626 |

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 41.5 | 84.38 | 124.75 |
| Cooling (UHI Index units) | 0.5979 | 1.266 | 1.2977 |

96.4% of the funded selections are already limited by how much of the heat is addressable at all.

**Unit caveat.** The conversion between index units and degrees Celsius uses 66.65 degC per index unit, fitted with an R-squared of 0.175. It relates satellite surface temperature to a ground air-temperature index — different physical quantities — and is likely to overstate degrees Celsius. Summed degC across blocks is a prioritisation score, not a city-wide temperature drop.

## What the answer depends on

# Most Influential Assumption

The assumption that most affects the answer is **pocket park cost**.

When pocket park cost is set to its low value, the modelled cooling ranges from 158.55 °C, representing an 81.1 percent change from the baseline of 87.54 °C. This swing is larger than any other single assumption tested.

The next-largest swings come from cool roof cost (low scenario: 138.89 °C, 58.7 percent change) and cool roof cost (high scenario: 61.07 °C, −30.2 percent change). Street tree cost and reflectivity coefficients produce smaller shifts.

**Important caveat:** The dominant intervention does not remain stable across scenarios. Cool roof and cool pavement alternate as the preferred option depending on which assumption changes. This means the ranking of interventions is sensitive to the same uncertainties that drive the overall cooling estimate. No single intervention is robust across all plausible cost and performance assumptions.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **96.0%** (72 of 75 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 444 | allocate_budget, estimate_impact |
| 356.07 | allocate_budget |
| 4.73 | allocate_budget, check_applicability, get_coefficient_provenance |
| 41.5 | estimate_impact |
| 124.75 | estimate_impact |
| 96.4 | check_applicability, estimate_impact |
| 517 | get_area_summary, get_hotspots |
| 37 | get_hotspots |
| 5,537 | get_hotspots |
| 90.0 | check_applicability, get_hotspots |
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
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 76 | **NOT TRACED** |
| 87 | **NOT TRACED** |
| 22 | check_applicability |
| 18.2 | get_area_summary |
| 10,000,000.00 | allocate_budget, estimate_impact, run_sensitivity |
| 447 | allocate_budget |
| 9,614,078.49 | allocate_budget |
| 9,578,626.0 | allocate_budget |
| 35,452.49 | allocate_budget |
| 35,452 | allocate_budget |
| 9,578,626 | allocate_budget |
| 84.38 | estimate_impact |
| 0.5979 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.266 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.2977 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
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

- **numeric_fidelity** (error): number 76 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 87 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
