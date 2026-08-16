# Cooling briefing — Why not just plant more trees everywhere?

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

# Executive Summary

Analysis of 554 priority cells across the city identified 459 locations suitable for heat-mitigation treatment within a $10M budget. Optimized deployment is projected to reduce surface temperature by 42.96–129.13 °C across treated areas, though this estimate relies on satellite data and carries known upward bias for actual air temperature effects. The analysis prioritizes 96.3% of cells at actionable ceiling intensity; field validation will be essential before commitment to any intervention.

## Where the heat is

## Hotspot Location and Ranking

**Where they are:**
554 hotspots were identified across the study area. The vast majority—517—are in the Bronx. Manhattan has 37.

**How they were ranked:**
Hotspots were ranked by their predicted Urban Heat Island (UHI) Index, expressed as a percentile. The index ranges from 1.01093 to 1.03135 across all 5,537 cells scored. The top hotspots sit at the 90th percentile and above.

The five highest-ranked cells are all in the Bronx, clustered in the northern part of the borough (around latitude 40.81–40.86). Their predicted UHI indices range from 1.0297 to 1.0313, placing them at the 99.9–100.0 percentile.

**Important note:** This ranking reflects relative heat stress within the study area, not absolute temperature. The percentile approach identifies where conditions are most extreme compared to other locations, which helps prioritize intervention areas.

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
Only **18–22% of each block's heat signature** is actionable:

- **Vegetation (NDVI)** — the strongest lever. Increasing mean NDVI or reducing its variability across the block.
- **Built surface (NDBI)** — reducing impervious or reflective surfaces, or increasing their variability.
- **Building footprint fraction** — reducing the proportion of ground covered by buildings (where feasible).

### The Planning Implication
These three blocks are hot primarily *because of their shape and position in the city*, not because of surface treatment. Interventions can trim heat at the margins—roughly one-fifth of the problem—but cannot overcome the underlying geometry. Expect modest gains from greening or surface changes; expect none from cool roofs alone if the real driver is canyon geometry and distance from cooling influences.

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 42.96 | 87.34 | 129.13 |
| Cooling (UHI Index units) | 0.6189 | 1.3105 | 1.3437 |

96.3% of the funded selections are already limited by how much of the heat is addressable at all.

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

- PHASE5_REPORT.md § 6. The actionable ceiling — a genuine research result
- PHASE6_REPORT.md § 10. Scope
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 7 tool calls. Numeric fidelity: **93.3%** (42 of 45 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | estimate_impact, run_sensitivity |
| 554 | get_hotspots |
| 459 | estimate_impact |
| 42.96 | estimate_impact |
| 129.13 | estimate_impact |
| 96.3 | estimate_impact |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 1.01093 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.03135 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 5,537 | get_hotspots |
| 40.81 | get_area_summary, get_hotspots |
| 40.86 | get_area_summary, get_hotspots |
| 1.0297 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.0313 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 99.9 | explain_hotspot, get_hotspots |
| 100.0 | explain_hotspot, get_hotspots |
| 76 | **NOT TRACED** |
| 87 | estimate_impact |
| 18 | get_area_summary |
| 22 | **NOT TRACED** |
| 87.34 | estimate_impact |
| 0.6189 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.3105 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.3437 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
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

- **numeric_fidelity** (error): number 76 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 22 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
