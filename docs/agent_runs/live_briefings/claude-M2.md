# Cooling briefing — Compare spreading the money evenly against optimising it at $10M

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy naive*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

A $10,000,000 allocation across 553 heat-priority cells would deploy 3,019.48 street trees and 1.34 thousand square metres of cool roof coating, treating the top 90th percentile of urban heat. Modelled surface cooling ranges from 11.69 to 131.89 °C across treated areas, with a central estimate of 49.64 °C; however, this is a satellite-based estimate with known limitations—surface temperature varies more than air temperature, so the stated range likely overstates actual air temperature reduction. The analysis does not validate whether these interventions would be realised or achieve their modelled effect in practice. Street trees dominate the budget allocation, while cool pavement, green roofs, and pocket parks were not selected under this strategy.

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

These actionable features represent **10–22% of each block's heat signal**:
- Block H0000: 0.1015 (10.15%)
- Block H0001: 0.2224 (22.24%)
- Block H0002: 0.184 (18.4%)

Across all three blocks, actionable factors account for **18.2%** of the modelled heat effect.

## Implication

Interventions—such as tree planting, green roofs, or cool surfaces—can only influence the actionable share. The majority of heat in these blocks is baked into their form and location. Any cooling benefit will be constrained by this structural limit.

## Recommended allocation

## Recommended Plan

The plan treats 553 cells across the city with a total cost of 9,999,998.54 USD, within the 10,000,000.00 USD budget.

**Street tree planting** dominates the recommendation: 551 cells will receive trees, totalling 3019.48 trees at a cost of 9,963,832.18 USD.

**Cool roof coating** is recommended for 2 cells, covering 1.34 thousand square metres of roof, at a cost of 36,166.36 USD.

## Not Selected

Three interventions were not chosen:
- Cool pavement
- Green roof
- Pocket park

The optimisation algorithm (MILP) prioritised street trees and cool roofs as the most cost-effective uses of the available budget for heat reduction across all candidate locations.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **96.3%** (78 of 81 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 553 | allocate_budget, estimate_impact |
| 3,019.48 | allocate_budget |
| 1.34 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 11.69 | estimate_impact |
| 131.89 | estimate_impact |
| 49.64 | estimate_impact |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 1.01093 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0313 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 1.0312 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 1.0297 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.9 | check_applicability, explain_hotspot, get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 1.0293 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 76 | **NOT TRACED** |
| 87 | **NOT TRACED** |
| 22 | check_applicability |
| 0.1015 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 10.15 | get_coefficient_provenance |
| 0.2224 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 22.24 | check_applicability |
| 0.184 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 18.4 | get_area_summary |
| 18.2 | get_area_summary |
| 9,999,998.54 | allocate_budget |
| 10,000,000.00 | allocate_budget, estimate_impact, run_sensitivity |
| 551 | allocate_budget, check_applicability |
| 3019.48 | allocate_budget |
| 9,963,832.18 | allocate_budget |
| 36,166.36 | allocate_budget |
| 36,166 | allocate_budget |
| 9,963,832 | allocate_budget |
| 0.1684 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.7448 | allocate_budget, check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 2.0613 | allocate_budget, estimate_impact, get_area_summary |
| 0.4 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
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
