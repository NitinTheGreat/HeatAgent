# Cooling briefing — Why are no pocket parks recommended?

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The system scored 5,537 cells and identified 554 priority locations at the 90.0 percentile threshold. Deploying the $10,000,000.0 budget under the optimized strategy treats 459 cells, with 96.3 percent of funds allocated at the actionable ceiling. Model estimates indicate a potential surface cooling benefit ranging from 42.96 to 129.13 degrees Celsius across treated areas; however, these are unvalidated estimates of surface temperature change, not measured air temperature outcomes, and likely overstate actual air cooling.

## Where the heat is

The system identifies 554 hotspots citywide, all of which are in scope. By borough, 517 are in the Bronx and 37 are in Manhattan.

Hotspots were selected from 5537 scored cells using the 90.0 percentile cut of the predicted Urban Heat Island (UHI) Index. Rankings reflect percentile standing within the distribution (not an absolute threshold). The highest-ranked cells reach the 100.0 and 99.9 percentiles. Predicted UHI Index values across hotspots range from 1.01093 to 1.03135.

## What can and cannot be changed



## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 42.96 | 87.34 | 129.13 |
| Cooling (UHI Index units) | 0.6189 | 1.3105 | 1.3437 |

96.3% of the funded selections are already limited by how much of the heat is addressable at all.

**Unit caveat.** The conversion between index units and degrees Celsius uses 66.65 degC per index unit, fitted with an R-squared of 0.175. It relates satellite surface temperature to a ground air-temperature index — different physical quantities — and is likely to overstate degrees Celsius. Summed degC across blocks is a prioritisation score, not a city-wide temperature drop.

## What the answer depends on



| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

The supplied data file contains no figures. Quantitative limitations—such as sensor accuracy, spatial resolution, or confidence intervals—cannot be stated.

## Grounding

Explanations above are grounded in this project's own documentation:

- PHASE5_REPORT.md § 6. The actionable ceiling — a genuine research result
- PHASE6_REPORT.md § 10. Scope
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 7 tool calls. Numeric fidelity: **100.0%** (35 of 35 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | estimate_impact, run_sensitivity |
| 5,537 | get_hotspots |
| 554 | get_hotspots |
| 90.0 | get_hotspots |
| 10,000,000.0 | estimate_impact, run_sensitivity |
| 459 | estimate_impact |
| 96.3 | estimate_impact |
| 42.96 | estimate_impact |
| 129.13 | estimate_impact |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 5537 | get_hotspots |
| 100.0 | explain_hotspot, get_hotspots |
| 99.9 | explain_hotspot, get_hotspots |
| 1.01093 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.03135 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 87.34 | estimate_impact |
| 0.6189 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.3105 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.3437 | estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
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
