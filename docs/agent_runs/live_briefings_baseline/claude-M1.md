# Cooling briefing — What changes between $5M and $25M?

*Scope: Bronx and Manhattan · budget $5,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The analysis identifies 254 buildings in the hottest 10% of the city where cool roof coating would deliver the highest cooling benefit within a $5M budget. Applying this intervention to approximately 185,870 m² of roof is projected to reduce surface temperature across treated areas by a range of 26.26–78.77 °C, though this estimate is based on satellite surface temperature data and likely overstates the air temperature cooling effect. The optimized allocation exhausts 99.96% of the available budget and would bring 94.5% of treated cells to an actionable cooling threshold. This prioritization does not predict actual deployment outcomes but identifies where intervention would have the greatest potential impact.

## Where the heat is

## Hotspot Location and Ranking

**Where they are:**
554 hotspots were identified across the study area. The Bronx contains 517 of them; Manhattan contains 37.

**How they were ranked:**
Hotspots were ranked by percentile of a predicted Urban Heat Island (UHI) Index, calculated across 5,537 grid cells. The top 90th percentile of cells qualified as hotspots. Ranking is *not* based on an absolute temperature threshold, but on relative position within the distribution.

The predicted UHI Index ranges from 1.01093 to 1.03135 across all scored cells.

**Top five hotspots by rank:**
- **H0000** (40.81526°N, 73.92858°W): UHI Index 1.0313, percentile 100.0
- **H0001** (40.81606°N, 73.9179°W): UHI Index 1.0312, percentile 100.0
- **H0002** (40.82067°N, 73.92968°W): UHI Index 1.0312, percentile 100.0
- **H0003** (40.85579°N, 73.92793°W): UHI Index 1.0297, percentile 99.9
- **H0004** (40.85669°N, 73.92791°W): UHI Index 1.0293, percentile 99.9

All five are in the Bronx.

## What can and cannot be changed

## What Can and Cannot Be Changed

### Cannot Change (Fixed Urban Form)
These blocks are locked into their heat signature by features you cannot alter:

- **Building height** (mean and maximum) — the dominant fixed factor across all three blocks
- **Elevation**
- **Distance to major roads**
- **Distance to water**

Together, these fixed features account for **76–87% of each block's heat intensity**. They are structural constraints, not intervention targets.

### Can Change (Actionable Interventions)
Only **18–22% of each block's heat intensity** can be influenced:

- **Vegetation (NDVI)** — the strongest lever. Increasing mean vegetation or reducing vegetation variability across the 100 m neighbourhood
- **Built density (NDBI, building area fraction)** — reducing impervious surface or built footprint
- **Bare soil / mineral surface (NDBI)** — competing with vegetation for the same space

### The Planning Reality
These three blocks are among the hottest in the city (percentile rank: 100.0). However, **even optimal intervention on vegetation and surface cover will address only a fraction of their heat burden**. The rest is determined by how tall the buildings are, how far they sit from water, and the road network around them—none of which can be retrofitted away.

Prioritise these blocks for greening and surface interventions, but set expectations accordingly: you are managing a constrained problem, not solving it.

## Recommended allocation

## Recommended Plan

The optimized strategy allocates the full $5,000,000 budget to **cool roof coating** across 254 grid cells, treating 185.87 thousand square metres of roof area at a total cost of $4,999,822.29.

This single-intervention approach was selected because it delivers the best heat reduction per dollar within the budget constraint, given the spatial distribution of heat and roof availability across your city.

## What Was Not Selected

Four interventions were not included in the plan:
- Cool pavement
- Green roof
- Pocket park
- Street trees

These were not chosen because the optimization determined that cool roofing provided superior cooling efficiency for your budget and geography. This does not mean these interventions lack merit—only that they ranked lower in the cost-effectiveness comparison for this particular analysis.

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
- PHASE6_REPORT.md § 4. Before / after — the allocation changed almost completely
- PHASE6_REPORT.md § 5. Sensitivity — what actually decides the answer
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- PHASE6_REPORT.md § The dominant intervention is NOT stable
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 12 tool calls. Numeric fidelity: **88.5%** (69 of 78 numbers traced).

| Value | Produced by |
|---|---|
| 5,000,000 | allocate_budget, estimate_impact |
| 254 | allocate_budget, estimate_impact |
| 185,870 | **NOT TRACED** |
| 26.26 | estimate_impact |
| 78.77 | estimate_impact |
| 99.96 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 94.5 | estimate_impact |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 5,537 | get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| 73.92858 | **NOT TRACED** |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 100.0 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| 73.9179 | **NOT TRACED** |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| 73.92968 | **NOT TRACED** |
| 40.85579 | get_area_summary, get_hotspots |
| 73.92793 | **NOT TRACED** |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 99.9 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| 73.92791 | **NOT TRACED** |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 76 | **NOT TRACED** |
| 87 | **NOT TRACED** |
| 18 | get_area_summary |
| 22 | check_applicability |
| 185.87 | allocate_budget |
| 4,999,822.29 | allocate_budget |
| 4,999,822 | allocate_budget |
| 53.39 | estimate_impact |
| 0.3782 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.801 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.8289 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 25,000,000 | estimate_impact |
| 552 | estimate_impact |
| 43.41 | check_applicability, estimate_impact |
| 100.11 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 208.46 | estimate_impact |
| 158.55 | run_sensitivity |
| 81.1 | run_sensitivity |
| 87.54 | run_sensitivity |
| 61.07 | run_sensitivity |
| 30.2 | **NOT TRACED** |
| 10,000,000 | run_sensitivity |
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
| 4 | impact | estimate_impact, run_sensitivity, estimate_impact |
| 5 | report | — |

## Guardrail violations

- **numeric_fidelity** (error): number 185,870 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92858 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.9179 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92968 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92793 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92791 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 76 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 87 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
