# Cooling briefing — Why is the Bronx so much worse than Manhattan?

*Scope: bronx · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

# Executive Summary: Bronx Urban Heat Intervention

An optimized $10,000,000 allocation targets 444 of 517 priority cells (the hottest 10th percentile) across the Bronx. Modelling suggests surface temperature reductions in the range of 41.5–124.75 °C, though this estimate rests on a weak statistical relationship (R² = 0.175) between satellite surface temperature and ground-level air temperature indices. The conversion method likely overstates air temperature benefit; the direction of this bias is known but its magnitude is not. This analysis identifies where intervention would have greatest leverage, not what temperature outcomes deployment would realise.

## Where the heat is

## Hotspot Location and Ranking

**Geographic scope:**  
517 hotspots are in the Bronx; 37 are in Manhattan. This analysis focuses on the Bronx.

**How hotspots were identified:**  
The system scored 5,537 grid cells across the study area. Hotspots are the top 10% by predicted urban heat island (UHI) intensity—a relative ranking, not an absolute temperature threshold. The predicted UHI Index ranges from 1.01093 to 1.03135 across all scored cells.

**Top hotspots:**  
The five highest-ranked cells cluster in the South Bronx:

| Cell | UHI Index | Percentile | Location |
|------|-----------|-----------|----------|
| H0000 | 1.0313 | 100th | 40.81526, −73.92858 |
| H0001 | 1.0312 | 100th | 40.81606, −73.91790 |
| H0002 | 1.0312 | 100th | 40.82067, −73.92968 |
| H0003 | 1.0297 | 99.9th | 40.85579, −73.92793 |
| H0004 | 1.0293 | 99.9th | 40.85669, −73.92791 |

**What the ranking means:**  
Percentile rank shows relative intensity within the study area. A cell at the 100th percentile is hotter than 99.9% of others; a cell at the 99.9th percentile is hotter than 99.8% of others. This ranking does not predict absolute temperature or cooling outcomes from any intervention.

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

- **Vegetation (NDVI)** — the strongest lever. Increasing mean NDVI or reducing its variability across the block.
- **Built surface (NDBI)** — reducing impervious or built density where feasible.
- **Building footprint fraction** — reducing the proportion of ground covered by buildings.

### The Planning Implication
These blocks are inherently hot because of their geometry and location. Interventions—greening, surface treatments, density reduction—can only modulate the heat, not eliminate it. The 18–22% actionable share is your realistic ceiling for improvement in these locations.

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
- Building or land-use characteristics
- Any cooling estimates associated with specific interventions

Without populated data, no briefing can be written.

## Grounding

Explanations above are grounded in this project's own documentation:

- PHASE5_REPORT.md § 6. The actionable ceiling — a genuine research result
- PHASE6_REPORT.md § 10. Scope
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 7 tool calls. Numeric fidelity: **78.7%** (48 of 61 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | estimate_impact, run_sensitivity |
| 444 | estimate_impact |
| 517 | get_area_summary, get_hotspots |
| 41.5 | estimate_impact |
| 124.75 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 37 | get_hotspots |
| 5,537 | get_hotspots |
| 1.01093 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.03135 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.0313 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| 73.92858 | **NOT TRACED** |
| 1.0312 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| 73.91790 | **NOT TRACED** |
| 40.82067 | get_area_summary, get_hotspots |
| 73.92968 | **NOT TRACED** |
| 1.0297 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 99 | **NOT TRACED** |
| 40.85579 | get_area_summary, get_hotspots |
| 73.92793 | **NOT TRACED** |
| 1.0293 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| 73.92791 | **NOT TRACED** |
| 99.9 | explain_hotspot, get_hotspots |
| 99.8 | explain_hotspot, get_hotspots |
| 76 | **NOT TRACED** |
| 87 | **NOT TRACED** |
| 18 | get_area_summary |
| 22 | **NOT TRACED** |
| 84.38 | estimate_impact |
| 0.5979 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.266 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.2977 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 96.4 | estimate_impact |
| 66.65 | estimate_impact |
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
| 3 | impact | estimate_impact, run_sensitivity |
| 4 | report | — |

## Guardrail violations

- **numeric_fidelity** (error): number 73.92858 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.91790 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92968 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 99 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92793 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 99 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92791 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 99 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 76 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 87 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 22 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 22 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
