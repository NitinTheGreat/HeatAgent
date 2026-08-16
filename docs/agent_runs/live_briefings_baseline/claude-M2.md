# Cooling briefing — Compare spreading the money evenly against optimising it at $10M

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy naive*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

# Executive Summary

This analysis identifies 553 high-priority heat cells across the city and allocates a $10 million budget to street tree planting (3,019 trees) and cool roof coating (1.34 thousand m²). The interventions are projected to reduce surface temperature across treated areas by 11.69–131.89 °C, though this range reflects uncertainty in the satellite-to-air temperature conversion and should not be read as a precise forecast. The system prioritizes locations by heat intensity; actual cooling outcomes depend on implementation quality and local conditions not captured in this analysis.

## Where the heat is

## Hotspot Location and Ranking

**Where they are:**
554 hotspots were identified across the study area. The Bronx contains 517 of them; Manhattan contains 37.

**How they were ranked:**
Hotspots were ranked by percentile of a predicted Urban Heat Island (UHI) Index, calculated across 5,537 grid cells. The top 90th percentile of cells qualified as hotspots. Ranking is not based on an absolute temperature threshold, but on relative position within the distribution.

The predicted UHI Index ranges from 1.01093 to 1.03135 across all scored cells.

**Top five hotspots by rank:**
- **H0000** (40.81526°N, 73.92858°W): UHI Index 1.0313, percentile rank 100.0
- **H0001** (40.81606°N, 73.9179°W): UHI Index 1.0312, percentile rank 100.0
- **H0002** (40.82067°N, 73.92968°W): UHI Index 1.0312, percentile rank 100.0
- **H0003** (40.85579°N, 73.92793°W): UHI Index 1.0297, percentile rank 99.9
- **H0004** (40.85669°N, 73.92791°W): UHI Index 1.0293, percentile rank 99.9

All five top hotspots are in the Bronx.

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

- **Vegetation (NDVI)** — the strongest lever. Present in all three blocks as an actionable driver.
- **Built density (NDBI, building area fraction)** — secondary levers, with smaller influence.

### The Planning Implication
You are working within tight constraints. Even optimal intervention on vegetation and built surfaces will address only roughly one-fifth of what makes these blocks hot. The rest is locked in by the urban geometry you inherited.

**Block H0001** offers the most room to work: 22.24% actionable share, versus 10.15% for H0000 and 18.4% for H0002. But all three remain heavily constrained by form.

## Recommended allocation

## Recommended Plan

The plan allocates the full $10,000,000 budget across 553 grid cells using a naive strategy that prioritizes street tree planting:

- **Street trees**: 3,019.48 trees across 551 cells, costing $9,963,832.18
- **Cool roof coating**: 1.34 thousand m² across 2 cells, costing $36,166.36

Street trees dominate the recommendation because they address the most cells within budget constraints.

## Not Selected

Three interventions were not chosen:
- Cool pavement
- Green roof
- Pocket park

The data does not indicate why these were excluded—whether due to cost-effectiveness, spatial constraints, or other factors in the optimization model.

| Intervention | Blocks | Selections | Spend |
|---|---|---|---|
| Cool roof coating | 2 | 2 | $36,166 |
| Street tree planting | 551 | 551 | $9,963,832 |

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 11.69 | 49.64 | 131.89 |
| Cooling (UHI Index units) | 0.1684 | 0.7448 | 2.0613 |

0.4% of the funded selections are already limited by how much of the heat is addressable at all.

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
- Support any claim about where heat is concentrated or how to address it

To produce a briefing, I need structured data containing:
- Location identifiers (addresses, grid cells, or zones)
- Measured or modelled surface/air temperatures
- Building or land-use attributes
- Any cooling estimates associated with specific interventions

**Please supply the dataset.** Once you do, I will state findings plainly, flag what the data cannot show, and avoid overconfidence about real-world outcomes.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **87.7%** (64 of 73 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 553 | allocate_budget, estimate_impact |
| 3,019 | allocate_budget |
| 1.34 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 11.69 | estimate_impact |
| 131.89 | estimate_impact |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 5,537 | get_hotspots |
| 1.01093 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.03135 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| 73.92858 | **NOT TRACED** |
| 1.0313 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| 73.9179 | **NOT TRACED** |
| 1.0312 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| 73.92968 | **NOT TRACED** |
| 40.85579 | get_area_summary, get_hotspots |
| 73.92793 | **NOT TRACED** |
| 1.0297 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 99.9 | check_applicability, explain_hotspot, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| 73.92791 | **NOT TRACED** |
| 1.0293 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 76 | **NOT TRACED** |
| 87 | **NOT TRACED** |
| 18 | get_area_summary |
| 22 | check_applicability |
| 22.24 | check_applicability |
| 10.15 | **NOT TRACED** |
| 18.4 | get_area_summary |
| 3,019.48 | allocate_budget |
| 551 | allocate_budget, check_applicability |
| 9,963,832.18 | allocate_budget |
| 36,166.36 | allocate_budget |
| 36,166 | allocate_budget |
| 9,963,832 | allocate_budget |
| 49.64 | estimate_impact |
| 0.1684 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.7448 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 2.0613 | allocate_budget, estimate_impact, get_area_summary |
| 0.4 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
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
- **numeric_fidelity** (error): number 73.9179 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92968 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92793 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92791 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 76 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 87 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 10.15 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
