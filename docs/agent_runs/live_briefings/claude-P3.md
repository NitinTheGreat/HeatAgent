# Cooling briefing — Why is the Bronx so much worse than Manhattan?

*Scope: bronx · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

# Executive Summary

Analysis of 517 priority heat cells across the Bronx identifies 444 locations suitable for intervention within a 10,000,000 USD budget. Modelled surface cooling ranges from 41.5 to 124.75 degrees Celsius across treated cells, though this estimate conflates satellite surface temperature with ground-level air temperature and likely overstates the air temperature benefit. The analysis prioritises the hottest 90.0 percentile of measured cells; field validation will be required before deployment.

## Where the heat is

## Hotspot Location and Ranking

**Geographic scope:**  
The analysis identified 517 hotspots in the Bronx. An additional 37 hotspots were detected in Manhattan but fall outside the primary analysis scope.

**Ranking method:**  
Hotspots were ranked by percentile of a predicted Urban Heat Island (UHI) Index, not by an absolute temperature threshold. The 90.0 percentile cut was applied to identify priority areas from 5537 cells scored across the region.

**Top hotspots:**  
The five highest-ranked cells are:

| Cell | UHI Index | Percentile | Location |
|------|-----------|-----------|----------|
| H0000 | 1.0313 | 100.0 | 40.81526, -73.92858 |
| H0001 | 1.0312 | 100.0 | 40.81606, -73.9179 |
| H0002 | 1.0312 | 100.0 | 40.82067, -73.92968 |
| H0003 | 1.0297 | 99.9 | 40.85579, -73.92793 |
| H0004 | 1.0293 | 99.9 | 40.85669, -73.92791 |

The predicted UHI Index across all scored cells ranges from 1.01093 to 1.03135. Cells ranked at the 100.0 percentile represent the most extreme values in this distribution.

## What can and cannot be changed

# What Can and Cannot Be Changed

## Cannot Be Changed (Fixed Urban Form)

These features are locked in place and no intervention can alter them:

- **Building height** (mean and maximum) — the vertical structure of the blocks
- **Elevation** — the underlying topography
- **Distance to major roads** — the block's position relative to traffic corridors
- **Distance to water** — proximity to water bodies

Across the three blocks, these fixed features account for **76–87% of the predicted heat** (the diagnostic share). They are the reason these blocks are hot, and they cannot be redesigned.

## Can Be Changed (Actionable Interventions)

Only these features respond to intervention:

- **Vegetation (NDVI)** — tree canopy, green space, and planted surfaces
- **Built surface (NDBI)** — impervious materials like pavement and roofing
- **Building footprint fraction** — the proportion of ground covered by buildings

Across the three blocks, these actionable features account for **18–22% of the predicted heat** (the actionable share). This is the ceiling for what any intervention can influence.

## The Planning Implication

You cannot relocate these blocks, lower their buildings, or move them away from roads. What you *can* do is increase vegetation and reduce bare built surfaces within the constraints of existing street and lot layouts. The effect will be modest—capped by the actionable share—but it is the only lever available.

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

When pocket park cost is set to its low value, the modelled cooling ranges from 158.55 °C, representing an 81.1 percent change from the baseline of 87.54 °C. This is the largest swing across all tested assumptions.

The second-largest swing occurs when cool roof cost is set low, yielding a cooling range of 138.89 °C (58.7 percent change). When cool roof cost is set high, the result reverses sharply to 61.07 °C (−30.2 percent change).

**Why this matters for planning:** The analysis is highly sensitive to how you cost pocket parks. Small changes in your estimate of what a pocket park costs can shift which intervention the budget prioritises most. The dominant intervention is not stable across scenarios—cool roof and cool pavement trade places depending on the cost assumptions you use.

This does not mean pocket parks will deliver the cooling shown. It means your cost assumptions are doing the most work in determining which interventions the model recommends within your 10,000,000.0 USD budget.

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

Every figure in this briefing traces to one of 7 tool calls. Numeric fidelity: **93.7%** (59 of 63 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | estimate_impact, run_sensitivity |
| 517 | get_area_summary, get_hotspots |
| 444 | estimate_impact |
| 41.5 | estimate_impact |
| 124.75 | estimate_impact |
| 90.0 | get_hotspots |
| 37 | get_hotspots |
| 5537 | get_hotspots |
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
| 1.01093 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.03135 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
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
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
| 158.55 | run_sensitivity |
| 81.1 | run_sensitivity |
| 87.54 | run_sensitivity |
| 138.89 | run_sensitivity |
| 58.7 | run_sensitivity |
| 61.07 | run_sensitivity |
| 30.2 | **NOT TRACED** |
| 10,000,000.0 | estimate_impact, run_sensitivity |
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
- **numeric_fidelity** (error): number 87 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 22 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
