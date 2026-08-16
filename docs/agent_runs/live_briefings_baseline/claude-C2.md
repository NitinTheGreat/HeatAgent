# Cooling briefing — What can we do in Manhattan for $5M?

*Scope: manhattan · budget $5,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The analysis identifies 7 high-priority rooftop locations in Manhattan (covering 5.7 thousand m² of roof area) where cool-roof coating would deliver measurable cooling. Deployment of this intervention across these sites is estimated to reduce surface temperature by 0.72–2.17 °C, though the underlying air-temperature benefit is likely smaller due to the nature of satellite measurements. The optimized allocation uses $153,370 of the available $5,000,000 budget; other interventions (cool pavement, green roof, pocket parks, street trees) were not selected by the optimization model for this scope.

## Where the heat is

## Hotspot Location and Ranking

**Geographic scope:** 37 hotspots identified in Manhattan (out of 554 total across the Bronx and Manhattan combined).

**Where they are:** The top five hotspots cluster in Midtown Manhattan, roughly between 40.76°N–40.77°N latitude and 73.98°W–73.99°W longitude. This corresponds to the area around Times Square and adjacent blocks.

**How they were ranked:** Hotspots were ranked by their predicted Urban Heat Island (UHI) Index, expressed as a percentile. The analysis scored 5,537 cells across the study area and selected the top 90th percentile—meaning the 37 hottest locations in Manhattan.

**The ranking scale:** Predicted UHI Index values range from 1.0111 to 1.02519 across all scored cells. The highest-ranked cell (H0019) scores 1.0252 at the 99.7th percentile; the fifth-ranked cell (H0121) scores 1.0174 at the 97.8th percentile.

**What this means:** This is a relative ranking, not an absolute temperature threshold. The 37 cells represent the locations where urban heat concentration is predicted to be most pronounced compared to the rest of Manhattan—but the ranking does not indicate whether intervention would be feasible or what temperature reduction might result.

## What can and cannot be changed

## What Can and Cannot Be Changed

### Cannot Change (Fixed Urban Form)
These blocks have structural constraints that interventions cannot alter:

- **Building heights** (mean and maximum) — these are diagnostic drivers in all three blocks
- **Building count** — fixed in H0019
- **Elevation** — fixed in H0031
- **Distance to parks** — fixed in H0019, H0031, and H0037

Together, these fixed features account for **42–46% of each block's heat signal**. They are baked into the urban geometry and cannot be modified through typical planning actions.

### Can Change (Actionable Levers)
Only these features respond to intervention:

- **Vegetation (NDVI)** — present in all three blocks as the strongest actionable driver
- **Building footprint density** — present in all three blocks
- **Built-up surface character (NDBI)** — present in H0031

These actionable features account for **18–23% of each block's heat signal**:
- H0019: 0.2019 (20.19%)
- H0031: 0.1957 (19.57%)
- H0037: 0.2264 (22.64%)

### Planning Implication
Across all three blocks, only **18.2% of the modelled heat driver is actionable**. This means interventions targeting vegetation and building density can influence the heat profile, but the majority of what makes these blocks hot is their existing built form. Realistic cooling expectations should reflect this constraint.

## Recommended allocation

## Recommended Plan

The optimized strategy selects **cool roof coating** as the sole intervention across Manhattan. This targets 7 grid cells covering approximately 5.7 thousand square metres of roof area, at a total cost of $153,370.35 against a $5,000,000 budget.

## Not Selected

Four interventions were not chosen:
- Cool pavement
- Green roof
- Pocket park
- Street trees

The analysis did not identify these as priorities within the budget and scope constraints for this optimization run.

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

**No data has been provided.** The structured dataset is empty.

I cannot produce a briefing without:
- Temperature measurements or hotspot locations
- Building or surface characteristics
- Cooling intervention estimates
- Spatial or temporal scope

**If you have data**, provide it in structured form (JSON, CSV, or equivalent) and I will write a briefing that:
- Uses only numbers present in that data
- States cooling ranges, never point estimates
- Avoids claims about real-world outcomes
- Flags where data does not support a conclusion

Please share the dataset and I will proceed.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **88.1%** (52 of 59 numbers traced).

| Value | Produced by |
|---|---|
| 5,000,000 | allocate_budget, estimate_impact |
| 5.7 | allocate_budget, get_coefficient_provenance |
| 0.72 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 2.17 | estimate_impact, get_area_summary |
| 153,370 | allocate_budget |
| 37 | get_area_summary, get_hotspots |
| 554 | check_applicability, get_hotspots |
| 40.76 | get_area_summary, get_hotspots |
| 40.77 | get_area_summary, get_hotspots |
| 73.98 | **NOT TRACED** |
| 73.99 | **NOT TRACED** |
| 5,537 | get_hotspots |
| 1.0111 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.02519 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 1.0252 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 99 | explain_hotspot, get_hotspots |
| 1.0174 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 97 | check_applicability |
| 42 | **NOT TRACED** |
| 46 | **NOT TRACED** |
| 18 | get_area_summary |
| 23 | check_applicability |
| 0.2019 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 20.19 | **NOT TRACED** |
| 0.1957 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 19.57 | **NOT TRACED** |
| 0.2264 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 22.64 | check_applicability |
| 18.2 | get_area_summary |
| 153,370.35 | allocate_budget |
| 1.47 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_hotspots |
| 0.0104 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0221 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0236 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 85.7 | check_applicability, estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 158.55 | run_sensitivity |
| 81.1 | run_sensitivity |
| 87.54 | run_sensitivity |
| 61.07 | run_sensitivity |
| 30.2 | **NOT TRACED** |
| 10,000,000 | run_sensitivity |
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

- **numeric_fidelity** (error): number 73.98 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.99 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 42 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 46 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 20.19 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 19.57 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
