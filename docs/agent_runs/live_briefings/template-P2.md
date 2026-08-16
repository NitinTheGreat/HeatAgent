# Cooling briefing — How confident are you in the tree canopy numbers?

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

Of 5537 city blocks assessed across the Bronx and Manhattan, 554 fall in the hottest 10% and are treated as hotspots. Estimated cooling is 42.96 to 129.13 degC summed across treated blocks (central estimate 87.34), equivalently 0.6189 to 1.3437 UHI Index units. These are estimates carried from published studies in other cities, not measurements taken here.

## Where the heat is

The hottest blocks are concentrated in one borough: 517 of the 554 hotspots are in the Bronx and 37 are in Manhattan. Blocks are ranked against each other by percentile rather than against a fixed temperature, because the model orders places more reliably than it pins down absolute values.

## What can and cannot be changed

Across these hotspots, about 18.2% of what the model attributes their heat to is something a city can change - vegetation and surface cover. The rest is fixed urban form: building height, elevation, distance to water. No amount of spending moves that part, so every estimate below should be read against that ceiling rather than against eliminating the heat.

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 42.96 | 87.34 | 129.13 |
| Cooling (UHI Index units) | 0.6189 | 1.3105 | 1.3437 |

96.3% of the funded selections are already limited by how much of the heat is addressable at all.

**Unit caveat.** The conversion between index units and degrees Celsius uses 66.65 degC per index unit, fitted with an R-squared of 0.175. It relates satellite surface temperature to a ground air-temperature index — different physical quantities — and is likely to overstate degrees Celsius. Summed degC across blocks is a prioritisation score, not a city-wide temperature drop.

## What the answer depends on

The assumption that moves the answer most is cost_pocket_park_low. The dominant intervention changes between scenarios, so the plan is not robust to every assumption. That is the figure most worth checking against local data before committing money.

| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

Nothing in this analysis has been built or measured on the ground. Cooling figures come from studies in other cities and are carried across with their full disagreement. The conversion to degrees Celsius approximates air temperature from satellite surface temperature and is likely to overstate it. The underlying readings are one hour of one afternoon.

## Grounding

Explanations above are grounded in this project's own documentation:

- PHASE5_REPORT.md § 6. The actionable ceiling — a genuine research result
- PHASE6_REPORT.md § 10. Scope
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 7 tool calls. Numeric fidelity: **100.0%** (29 of 29 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | estimate_impact, run_sensitivity |
| 5537 | get_hotspots |
| 554 | get_hotspots |
| 42.96 | estimate_impact |
| 129.13 | estimate_impact |
| 87.34 | estimate_impact |
| 0.6189 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.3437 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 18.2 | get_area_summary |
| 1.3105 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 96.3 | estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, run_sensitivity |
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
| 3 | impact | estimate_impact, run_sensitivity |
| 4 | report | — |
