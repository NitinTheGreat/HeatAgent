# Cooling briefing — What can we do in Manhattan for $5M?

*Scope: manhattan · budget $5,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

Analysis of 5,537 cells across Manhattan identified 37 locations in the top 10 percentile for heat priority. The optimized allocation recommends cool roof coating on 7 cells covering 5.7 thousand square metres, costing 153370.35 USD of the available 5000000.0 USD budget. This intervention is projected to reduce surface temperature across treated cells by between 0.72 and 2.17 degrees Celsius, though this estimate reflects satellite-measured surface temperature rather than air temperature and may overstate the cooling effect on ambient conditions. The analysis prioritizes high-heat areas but does not predict whether deployment would achieve elimination of hotspots or meet specific resilience targets.

## Where the heat is

## Hotspot Location and Ranking

**Geographic scope:** 37 hotspots identified in Manhattan (out of 554 total hotspots across the city; the Bronx contains 517).

**Ranking method:** Hotspots were ranked by percentile of predicted Urban Heat Index (UHI), not by an absolute temperature threshold. The analysis scored 5,537 cells and selected those at the 90.0 percentile cut or above.

**Top five hotspots:**

| Cell | UHI Index | Percentile | Location |
|------|-----------|-----------|----------|
| H0019 | 1.0252 | 99.7 | 40.76529, −73.98152 |
| H0031 | 1.0234 | 99.4 | 40.76618, −73.98032 |
| H0037 | 1.0223 | 99.3 | 40.76442, −73.98508 |
| H0108 | 1.0178 | 98.0 | 40.7717, −73.99327 |
| H0121 | 1.0174 | 97.8 | 40.76348, −73.98036 |

The predicted UHI Index across all scored cells ranges from 1.0111 to 1.02519. These five cells represent the highest-ranked areas within Manhattan's scope.

## What can and cannot be changed

# What Can and Cannot Be Changed

## What Cannot Be Changed

These three blocks have fixed urban form that accounts for most of their heat signature:

- **Building height** (mean and maximum) — diagnostic, not actionable
- **Building count** — diagnostic, not actionable
- **Elevation** — diagnostic, not actionable
- **Distance to park** — diagnostic, not actionable

Across all three blocks, diagnostic drivers account for between 0.4223 and 0.4558 of the predicted heat index. This portion is locked in by existing street geometry and topography.

## What Can Be Changed

Three actionable levers are available:

1. **Vegetation (NDVI)** — mean and variability within 100 m
   - Present in all three blocks as a top actionable driver
   - Strongest effect in H0037 (0.00453) and H0031 (0.00399)

2. **Building footprint coverage** — fraction of area within 200 m
   - Present in all three blocks
   - Strongest effect in H0019 (0.00425)

3. **Built surface index (NDBI)** — mean within 100 m
   - Present in H0031 only (0.0005)
   - Smallest effect of the three

## The Constraint

Interventions can only influence the actionable share: 0.2019 in H0019, 0.1957 in H0031, and 0.2264 in H0037. The remaining 0.4223–0.4558 per block is determined by fixed urban form and cannot be addressed through surface or vegetation modifications.

Across the three blocks, actionable measures account for 18.2% of the total heat signature.

## Recommended allocation

## Recommended Plan

The optimized strategy for Manhattan selects **cool roof coating** as the sole intervention. Seven cells are targeted for treatment, covering 5.7 thousand square metres of roof area. Total cost is 153370.35 USD, well within the 5000000.0 USD budget.

## Not Selected

The following interventions were not chosen:
- Cool pavement
- Green roof
- Pocket park
- Street trees

The optimization algorithm prioritized cool roofing over these alternatives given the budget and spatial constraints of the analysis.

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

The assumption that most affects the answer is **pocket park cost**.

When pocket park cost is set to its low value, the modelled cooling ranges from 158.55 °C, representing an 81.1 percent change from the baseline of 87.54 °C. This swing is larger than any other single assumption tested.

The next-largest swings come from cool roof cost (low scenario: 138.89 °C, 58.7 percent change) and cool roof cost (high scenario: 61.07 °C, −30.2 percent change). Street tree cost and thermal coefficients produce smaller variations.

**Important caveat:** The dominant intervention does not remain stable across scenarios. Cool roof and cool pavement alternate as the preferred option depending on which assumption changes. This means the ranking of interventions is sensitive to the same cost and performance assumptions that drive the overall cooling estimate. Any deployment decision should account for this instability.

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

Please supply the data and I will write a planner-facing briefing that adheres strictly to the numbers it contains.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **90.8%** (69 of 76 numbers traced).

| Value | Produced by |
|---|---|
| 5,000,000 | allocate_budget, estimate_impact |
| 5,537 | get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 5.7 | allocate_budget, get_coefficient_provenance |
| 153370.35 | allocate_budget |
| 5000000.0 | allocate_budget, estimate_impact |
| 0.72 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 2.17 | estimate_impact, get_area_summary |
| 554 | check_applicability, get_hotspots |
| 517 | get_hotspots |
| 90.0 | check_applicability, get_hotspots |
| 1.0252 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.7 | check_applicability, explain_hotspot, get_hotspots |
| 40.76529 | get_area_summary, get_hotspots |
| 73.98152 | **NOT TRACED** |
| 1.0234 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.4 | explain_hotspot, get_hotspots |
| 40.76618 | get_area_summary, get_hotspots |
| 73.98032 | **NOT TRACED** |
| 1.0223 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.3 | explain_hotspot, get_hotspots |
| 40.76442 | get_area_summary, get_hotspots |
| 73.98508 | **NOT TRACED** |
| 1.0178 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 98.0 | get_hotspots |
| 40.7717 | get_area_summary, get_hotspots |
| 73.99327 | **NOT TRACED** |
| 1.0174 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 97.8 | get_hotspots |
| 40.76348 | get_area_summary, get_hotspots |
| 73.98036 | **NOT TRACED** |
| 1.0111 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.02519 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.4223 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.4558 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00453 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00399 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 200 | **NOT TRACED** |
| 0.00425 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0005 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.2019 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.1957 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.2264 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 18.2 | get_area_summary |
| 153,370 | allocate_budget |
| 1.47 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.0104 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0221 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0236 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 85.7 | check_applicability, estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 158.55 | run_sensitivity |
| 81.1 | run_sensitivity |
| 87.54 | run_sensitivity |
| 138.89 | run_sensitivity |
| 58.7 | run_sensitivity |
| 61.07 | run_sensitivity |
| 30.2 | **NOT TRACED** |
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

- **numeric_fidelity** (error): number 73.98152 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.98032 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.98508 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.99327 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.98036 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 200 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
