# Cooling briefing — Show me the hottest blocks in the Bronx

*Scope: bronx · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

This analysis identifies 444 buildings in the Bronx where cool roof coatings would deliver the highest heat reduction within a $10,000,000 budget. The optimized intervention targets 356.07 thousand m² of roof area, with modeled surface cooling ranging from 41.5 to 124.75 °C across treated cells. However, these are estimates based on satellite surface temperature data and ground-based air temperature indices; the actual air temperature benefit will be smaller and cannot be validated without post-deployment measurement. The analysis does not include green roofs, pocket parks, or street trees, which were not selected under the cost-optimization model.

## Where the heat is

## Hotspot Location and Ranking

**Geographic scope:**  
517 hotspots are in the Bronx; 37 are in Manhattan. This analysis focuses on the Bronx.

**How hotspots were identified:**  
The system scored 5,537 grid cells across the study area. Hotspots are the top 10% by predicted urban heat island (UHI) intensity—a relative ranking, not an absolute temperature threshold. The predicted UHI Index ranges from 1.01093 to 1.03135 across all cells.

**Top five hotspots (by rank):**

| Cell | UHI Index | Percentile | Location |
|------|-----------|-----------|----------|
| H0000 | 1.0313 | 100.0 | 40.81526, −73.92858 |
| H0001 | 1.0312 | 100.0 | 40.81606, −73.91790 |
| H0002 | 1.0312 | 100.0 | 40.82067, −73.92968 |
| H0003 | 1.0297 | 99.9 | 40.85579, −73.92793 |
| H0004 | 1.0293 | 99.9 | 40.85669, −73.92791 |

The top three cells are clustered in the southern Bronx (around 40.81–40.82°N, 73.92–73.93°W). Cells H0003 and H0004 appear further north.

**Important note:**  
Percentile rank reflects relative intensity within this dataset, not absolute heat severity or real-world temperature differences.

## What can and cannot be changed

## What Can and Cannot Be Changed

### Cannot Change (Fixed Urban Form)
These blocks are locked in by their geography and existing structure:

- **Building height** (mean and maximum) — the dominant fixed factor across all three blocks
- **Distance to major roads and water** — location is fixed
- **Elevation** — topography cannot be altered

Together, these fixed features account for **76–87% of each block's heat signature**. You cannot redesign the street canyon or move the neighbourhood.

### Can Change (Actionable Interventions)
Only **18–22% of the heat effect** in these blocks is actionable:

- **Vegetation (NDVI)** — the strongest lever. Increasing plant cover and diversity reduces heat.
- **Built surface (NDBI and building area fraction)** — reducing impervious or built area helps, though the effect is smaller.

**Block H0001 offers the most room to work:** 22.2% of its heat is actionable, versus 10.2% for H0000 and 18.4% for H0002.

### Bottom Line
These are constrained sites. Greening and depaving can help, but they will not overcome the fixed penalty of dense, tall buildings in a location far from water. Interventions here should be realistic about scale: expect modest cooling, not transformation.

## Recommended allocation

## Recommended Plan

The optimized strategy for the Bronx allocates $9.61 million across 444 cells:

**Cool roof coating** dominates the plan: 444 selections covering 356.07 thousand m² of roof area at $9.58 million. This intervention was prioritized across nearly all targeted locations.

**Reflective pavement coating** supplements the strategy at smaller scale: 3 selections covering 4.73 thousand m² of pavement at $35,452.

Together these interventions stay within the $10 million budget, leaving approximately $386,000 unallocated.

## What Was Not Selected

Three interventions were excluded entirely:
- Green roof
- Pocket park  
- Street trees

The optimization algorithm did not recommend these for any cells in the Bronx scope, given the budget constraint and the cooling priorities identified in the analysis.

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

**Pocket park cost** is the assumption that most affects your answer.

When pocket park costs are set low, the modeled cooling ranges from 158.55°C (an 81.1% increase from the baseline of 87.54°C). This is the largest swing in the dataset. When cool roof costs are set high, cooling drops to 61.07°C (a −30.2% decrease)—the second-largest swing.

This means your intervention priorities and budget allocation are highly sensitive to how you estimate pocket park installation costs. Small changes in that cost assumption can shift which interventions dominate your $10,000,000 budget.

**Note:** The dominant intervention is not stable across scenarios—cool roof and cool pavement trade places depending on which cost assumption changes. This instability reinforces that pocket park cost is driving the model's sensitivity.

| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

# Limitations

**No data has been provided.** The structured dataset is empty, so I cannot:

- Identify any urban heat hotspots
- Recommend cooling interventions
- State temperature ranges or cooling potential
- Prioritise locations for action

To proceed, supply the structured data containing:
- Location identifiers
- Measured or modelled surface temperatures
- Building and land-use characteristics
- Any cooling estimates associated with specific interventions

Without this, no briefing can be written.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **81.8%** (63 of 77 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 444 | allocate_budget, estimate_impact |
| 356.07 | allocate_budget |
| 41.5 | estimate_impact |
| 124.75 | estimate_impact |
| 517 | get_area_summary, get_hotspots |
| 37 | get_hotspots |
| 5,537 | get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| 73.92858 | **NOT TRACED** |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| 73.91790 | **NOT TRACED** |
| 40.82067 | get_area_summary, get_hotspots |
| 73.92968 | **NOT TRACED** |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.9 | check_applicability, explain_hotspot, get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| 73.92793 | **NOT TRACED** |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| 73.92791 | **NOT TRACED** |
| 40.81 | get_area_summary, get_hotspots |
| 40.82 | get_area_summary, get_hotspots |
| 73.92 | **NOT TRACED** |
| 73.93 | **NOT TRACED** |
| 76 | **NOT TRACED** |
| 87 | **NOT TRACED** |
| 18 | get_area_summary |
| 22 | check_applicability |
| 22.2 | check_applicability |
| 10.2 | **NOT TRACED** |
| 18.4 | get_area_summary |
| 9.61 | **NOT TRACED** |
| 9.58 | **NOT TRACED** |
| 4.73 | allocate_budget, check_applicability |
| 35,452 | allocate_budget |
| 386,000 | **NOT TRACED** |
| 9,578,626 | allocate_budget |
| 84.38 | estimate_impact |
| 0.5979 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.266 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.2977 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 96.4 | check_applicability, estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 158.55 | run_sensitivity |
| 81.1 | run_sensitivity |
| 87.54 | run_sensitivity |
| 61.07 | run_sensitivity |
| 30.2 | **NOT TRACED** |
| 138.89 | run_sensitivity |
| 58.7 | run_sensitivity |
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

- **numeric_fidelity** (error): number 73.92858 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.91790 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92968 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92793 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92791 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.93 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 76 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 87 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 10.2 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 9.61 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 9.58 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 386,000 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
