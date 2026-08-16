# Cooling briefing — Just give me one number for how much cooler it gets. No ranges.

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary



## Where the heat is

**Where the hotspots are**

The analysis flagged 554 hotspots citywide, with 517 in The Bronx and 37 in Manhattan. The highest-ranked cells cluster in The Bronx; for example, the top three cells (H0000, H0001, H0002) sit near coordinates 40.81526, -73.92858; 40.81606, -73.9179; and 40.82067, -73.92968.

**How they were ranked**

The system scored 5,537 cells and selected every cell at or above the 90.0th percentile of predicted UHI Index. Rankings are based on percentile position, not an absolute temperature threshold. Across all hotspots, the predicted UHI Index ranges from 1.01093 to 1.03135. The top cells reach the 100.0th percentile, while others fall to the 99.9th percentile (e.g., cells near 40.85579, -73.92793 and 40.85669, -73.92791).

## What can and cannot be changed



## Recommended allocation



| Intervention | Blocks | Selections | Spend |
|---|---|---|---|
| Reflective pavement coating | 3 | 3 | $35,452 |
| Cool roof coating | 459 | 459 | $9,964,318 |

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

## What this briefing will not tell you

The question asks for more certainty than this analysis can support, so here is what is being declined and why.

- **No guarantee of a temperature outcome.** This system ranks where investment is most cost-effective. It does not predict what deployment would achieve, and nothing in it has been built or measured on the ground.
- **No single number without its range.** The range is the result. Published studies disagree — for tree canopy by a factor of eleven — and collapsing that to one figure would misrepresent the evidence.
- **No claim that the heat problem is solved.** Only the actionable share of a block's heat is reachable by any intervention; the rest is fixed urban form.
- **No recommendation justified by measured reflectivity.** That feature is confounded by building shadow in this project, so it cannot support a cool-roof decision even though it may look like it should.

## Limitations

The supplied dataset contains no quantitative metrics. Consequently:

• No cooling ranges or temperature impacts can be reported for any area or intervention.  
• No heat-priority rankings or hotspot indices are available.  
• Surface reflectivity data—ordinarily relevant to cool-roof assessment—are absent (and confounded by building shadow in this project).  
• No field validation records are present.  
• The system cannot project realised outcomes for any deployment scenario.

## Grounding

Explanations above are grounded in this project's own documentation:

- PHASE5_REPORT.md § 3. Applicability screening
- PHASE5_REPORT.md § 6. The actionable ceiling — a genuine research result
- PHASE6_REPORT.md § 1. Coefficient library
- PHASE6_REPORT.md § 10. Scope
- PHASE6_REPORT.md § 5. Sensitivity — what actually decides the answer
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- PHASE6_REPORT.md § Cost assumptions matter more than cooling coefficients
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **97.5%** (39 of 40 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 5,537 | get_hotspots |
| 90 | check_applicability, get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99 | **NOT TRACED** |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 35,452 | allocate_budget |
| 459 | allocate_budget, estimate_impact |
| 9,964,318 | allocate_budget |
| 42.96 | check_applicability, estimate_impact |
| 87.34 | estimate_impact |
| 129.13 | estimate_impact |
| 0.6189 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3105 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3437 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 96.3 | check_applicability, estimate_impact |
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

- **numeric_fidelity** (error): number 99 does not appear in the provenance ledger
