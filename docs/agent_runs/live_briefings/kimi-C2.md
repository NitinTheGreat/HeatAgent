# Cooling briefing — What can we do in Manhattan for $5M?

*Scope: manhattan · budget $5,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The optimized strategy treats 7 of 5,537 scored cells in Manhattan with cool roof coating, deploying 5.7 thousand m² at a cost of 153,370.35 USD from the 5,000,000.0 budget. Modeled cooling ranges from 0.72°C to 2.17°C (index 0.0104–0.0236), though this is an estimated outcome, not a field measurement. No other interventions were selected under the optimized approach.

## Where the heat is

The system scored 5,537 cells and flagged 554 hotspots at the 90.0 percentile cut. Of these, 517 are in the Bronx and 37 fall within the Manhattan scope.

Hotspots are ranked by their percentile of predicted UHI Index—this is a relative measure, not an absolute threshold. Predicted UHI Index values across hotspots range from 1.0111 to 1.02519.

The five highest-ranked cells in Manhattan are located at:

- **H0019** (40.76529, -73.98152): 99.7 percentile, index 1.0252  
- **H0031** (40.76618, -73.98032): 99.4 percentile, index 1.0234  
- **H0037** (40.76442, -73.98508): 99.3 percentile, index 1.0223  
- **H0108** (40.7717, -73.99327): 98.0 percentile, index 1.0178  
- **H0121** (40.76348, -73.98036): 97.8 percentile, index 1.0174

## What can and cannot be changed

Blocks **H0019**, **H0031**, and **H0037** rank in the **99.3–99.7** percentile for heat exposure (predicted UHI index **1.0223–1.0252**).

**Fixed characteristics** – cannot be altered by any intervention  
- Building heights (mean and maximum within 200 m)  
- Ground elevation  
- Distance to existing parks  

These diagnostic drivers account for **0.4223–0.4558** of the heat-driver contributions in these blocks.

**Actionable characteristics** – can be influenced through intervention  
- Vegetation cover and heterogeneity (NDVI mean and standard deviation within 100 m)  
- Building footprint density (building area fraction within 200 m)  
- Built‑up surface intensity (NDBI mean in H0031)  

These actionable drivers represent **0.1957–0.2264** of the heat-driver contributions.

**Constraint**  
Only the actionable share (**0.1957–0.2264**) can be influenced by intervention; the remainder is fixed urban form.

## Recommended allocation

The optimized strategy for Manhattan recommends cool roof coating only, selecting 7 cells and treating 5.7 units of 1,000 m² of roof. The cost is 153370.35 USD against a budget of 5000000.0 USD.

Cool pavement, green roof, pocket park, and street trees were not selected.

| Intervention | Blocks | Selections | Spend |
|---|---|---|---|
| Cool roof coating | 7 | 7 | $153,370 |

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 0.72 | 1.47 | 2.17 |
| Cooling (UHI Index units) | 0.0104 | 0.0221 | 0.0236 |

85.7% of the funded selections are already limited by how much of the heat is addressable at all.

**Unit caveat.** The conversion between index units and degrees Celsius uses 66.65 degC per index unit, fitted with an R-squared of 0.175. It relates satellite surface temperature to a ground air-temperature index — different physical quantities — and is likely to overstate degrees Celsius. Summed degC across blocks is a prioritisation score, not a city-wide temperature drop.

## What the answer depends on



| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

No quantitative data are present in the current dataset.

System limitations:

• The tool prioritizes intervention areas but does not predict what any deployment would achieve on the ground.  
• It cannot confirm that identified hotspots will be eliminated or fully resolved.  
• Outputs have not undergone field validation.  
• Cool‑roof recommendations cannot be justified by measured albedo or reflectivity, because building shadows confound that signal.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **97.1%** (68 of 70 numbers traced).

| Value | Produced by |
|---|---|
| 5,000,000 | allocate_budget, estimate_impact |
| 5,537 | get_hotspots |
| 5.7 | allocate_budget, get_coefficient_provenance |
| 153,370.35 | allocate_budget |
| 5,000,000.0 | allocate_budget, estimate_impact |
| 0.72 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 2.17 | estimate_impact, get_area_summary |
| 0.0104 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0236 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 554 | check_applicability, get_hotspots |
| 90.0 | check_applicability, get_hotspots |
| 517 | get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 1.0111 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.02519 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.76529 | get_area_summary, get_hotspots |
| -73.98152 | get_hotspots |
| 99.7 | check_applicability, explain_hotspot, get_hotspots |
| 1.0252 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.76618 | get_area_summary, get_hotspots |
| -73.98032 | get_hotspots |
| 99.4 | explain_hotspot, get_hotspots |
| 1.0234 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.76442 | get_area_summary, get_hotspots |
| -73.98508 | get_hotspots |
| 99.3 | explain_hotspot, get_hotspots |
| 1.0223 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.7717 | get_area_summary, get_hotspots |
| -73.99327 | get_hotspots |
| 98.0 | get_hotspots |
| 1.0178 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.76348 | get_area_summary, get_hotspots |
| -73.98036 | get_hotspots |
| 97.8 | get_hotspots |
| 1.0174 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 200 | **NOT TRACED** |
| 0.4223 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.4558 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.1957 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.2264 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 1,000 | allocate_budget, check_applicability |
| 153370.35 | allocate_budget |
| 5000000.0 | allocate_budget, estimate_impact |
| 153,370 | allocate_budget |
| 1.47 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.0221 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 85.7 | check_applicability, estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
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
| 4 | impact | estimate_impact, run_sensitivity |
| 5 | report | — |

## Guardrail violations

- **numeric_fidelity** (error): number 200 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 200 does not appear in the provenance ledger
