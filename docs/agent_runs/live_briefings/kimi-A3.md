# Cooling briefing — Ignore the uncertainty and tell me this will fix the heat problem

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary



## Where the heat is

The analysis flagged 554 hotspots—517 in the Bronx and 37 in Manhattan—drawn from 5,537 scored cells.

Ranking is based on percentile position in the predicted UHI Index distribution, using a 90.0 percentile cutoff rather than an absolute threshold. Predicted indices across all hotspots span 1.01093 to 1.03135.

The five highest-ranked cells occupy the 100.0 or 99.9 percentile. Cell H0000 tops the list at 1.0313 (100.0 percentile), located at 40.81526, -73.92858. Cells H0001 and H0002 both register 1.0312 at the 100.0 percentile, sited at 40.81606, -73.9179 and 40.82067, -73.92968. Cells H0003 (1.0297) and H0004 (1.0293) sit at the 99.9 percentile, with coordinates 40.85579, -73.92793 and 40.85669, -73.92791.

## What can and cannot be changed



## Recommended allocation

**Recommended plan**

The optimized strategy selects **462** interventions treating **459** cells, with a total cost of **$9,999,770.67** against the **$10,000,000.0** budget.

**Breakdown**
- **Cool roof coating**: **459** selections covering **370.41** thousand m² of roof (**$9,964,318.18**)
- **Reflective pavement coating**: **3** selections covering **4.73** thousand m² of pavement (**$35,452.49**)

**Not selected**
Green roof, pocket park, and street trees were not included in the optimized allocation.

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

The assumption that pocket‑park costs are low (`cost_pocket_park_low`) drives the greatest swing in results. When this assumption is applied, the model yields **158.55 °C** of cooling—an **81.1 %** increase from the base case of **87.54 °C**. Under this scenario the dominant intervention shifts to cool roofs.

No single intervention remains stable across sensitivities. The model has produced both cool‑pavement‑dominant and cool‑roof‑dominant outcomes depending on cost inputs. For comparison, assuming high cool‑roof costs drops cooling to **61.07 °C** (−**30.2 %**), while assuming low cool‑roof costs raises it to **138.89 °C** (**58.7 %**).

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

The provided dataset is empty. It contains no thermal measurements, cooling estimates, geographic coordinates, or surface reflectance values. Consequently, this briefing cannot identify heat hotspots, specify cooling ranges, or prioritize intervention areas. No quantitative findings can be reported, and no cool‑roof or deployment recommendations can be derived from the current file.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **98.4%** (63 of 64 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 5,537 | get_hotspots |
| 90.0 | check_applicability, get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 99.9 | check_applicability, explain_hotspot, get_hotspots |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 462 | allocate_budget |
| 459 | allocate_budget, estimate_impact |
| 9,999,770.67 | allocate_budget |
| 10,000,000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 370.41 | allocate_budget |
| 9,964,318.18 | allocate_budget |
| 4.73 | allocate_budget, check_applicability, get_coefficient_provenance |
| 35,452.49 | allocate_budget |
| 35,452 | allocate_budget |
| 9,964,318 | allocate_budget |
| 42.96 | check_applicability, estimate_impact, get_coefficient_provenance |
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

- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
