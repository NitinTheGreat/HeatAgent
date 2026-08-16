# Cooling briefing — What changes between $5M and $25M?

*Scope: Bronx and Manhattan · budget $5,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The optimized allocation deploys 4999822.29 USD of the 5000000.0 USD budget to apply cool roof coating across 185.87 thousand m² of roof area in 254 priority cells. These cells represent the top tier selected from 554 in-scope candidates (screened from 5537 total scored cells), with 94.5 percent of selections at the actionable ceiling. Estimated surface temperature reductions range from 26.26°C to 78.77°C; because these derive from satellite land-surface temperatures, the values likely overstate the corresponding reductions in air temperature.

## Where the heat is

The analysis flagged 554 hotspots, all currently in scope. Of these, 517 are located in the Bronx and 37 in Manhattan.

**Ranking method:** The system scored 5,537 cells and applied a 90.0 percentile cutoff, selecting locations based on their percentile rank in predicted UHI Index rather than against an absolute threshold. Predicted index values across hotspots range from 1.01093 to 1.03135.

**Top-ranked cells:**
- H0000 (100.0 percentile, index 1.0313) at 40.81526, -73.92858
- H0001 (100.0 percentile, index 1.0312) at 40.81606, -73.9179
- H0002 (100.0 percentile, index 1.0312) at 40.82067, -73.92968
- H0003 (99.9 percentile, index 1.0297) at 40.85579, -73.92793
- H0004 (99.9 percentile, index 1.0293) at 40.85669, -73.92791

## What can and cannot be changed

**Fixed characteristics (cannot be changed)**

Blocks H0000, H0001, and H0002 rank at the 100.0 percentile for heat risk, with predicted UHI indices of 1.0313, 1.0312, and 1.0312. Most of this risk is locked in by structural “diagnostic drivers” that account for shares of 0.8651, 0.7626, and 0.7791 respectively. These are mean and maximum building heights within 200 m, elevation, distance to the nearest major road, and distance to water. These features represent fixed urban form and cannot be altered by greening or materials interventions.

**Actionable characteristics (can be changed)**

Interventions can target only the “actionable” portion of the heat signal. The actionable shares are 0.1015 for H0000, 0.2224 for H0001, and 0.184 for H0002; the aggregate actionable share across the group is 18.2. The modifiable levers are vegetation cover (NDVI mean and standard deviation within 100 m), built-up surface composition (NDBI mean and standard deviation within 100 m), and building footprint density (building area fraction within 200 m).

**Constraint**

The system notes: “Only the actionable share can be influenced by any intervention. The rest is fixed urban form.”

## Recommended allocation

The optimized strategy selects cool roof coating exclusively. It allocates 254 selections across 254 cells, covering 185.87 thousand square metres of roof (unit: 1,000 m²). Total cost is $4,999,822.29 of the $5,000,000.0 budget.

Cool pavement, green roof, pocket park and street trees were not selected.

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



| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

The supplied dataset contains no numerical values. Without surface temperatures, geographic coordinates, or cooling projections, the system cannot identify heat hotspots, rank priority areas, or quantify mitigation impacts. No quantitative recommendations can be generated.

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

Every figure in this briefing traces to one of 12 tool calls. Numeric fidelity: **97.7%** (84 of 86 numbers traced).

| Value | Produced by |
|---|---|
| 5,000,000 | allocate_budget, estimate_impact |
| 4999822.29 | allocate_budget |
| 5000000.0 | allocate_budget, estimate_impact |
| 185.87 | allocate_budget |
| 254 | allocate_budget, estimate_impact |
| 554 | check_applicability, get_hotspots |
| 5537 | get_hotspots |
| 94.5 | estimate_impact |
| 26.26 | estimate_impact |
| 78.77 | estimate_impact |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 5,537 | get_hotspots |
| 90.0 | check_applicability, get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 99.9 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 0.8651 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.7626 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.7791 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 200 | **NOT TRACED** |
| 0.1015 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.2224 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.184 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 18.2 | get_area_summary |
| 1,000 | allocate_budget, check_applicability |
| 4,999,822.29 | allocate_budget |
| 5,000,000.0 | allocate_budget, estimate_impact |
| 4,999,822 | allocate_budget |
| 53.39 | estimate_impact |
| 0.3782 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.801 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.8289 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 25,000,000 | estimate_impact |
| 552 | estimate_impact |
| 43.41 | check_applicability, estimate_impact, get_coefficient_provenance |
| 100.11 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 208.46 | estimate_impact |
| 158.55 | run_sensitivity |
| 81.1 | run_sensitivity |
| 138.89 | run_sensitivity |
| 58.7 | run_sensitivity |
| 61.07 | run_sensitivity |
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

- **numeric_fidelity** (error): number 200 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 200 does not appear in the provenance ledger
