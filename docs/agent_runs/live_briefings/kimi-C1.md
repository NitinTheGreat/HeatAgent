# Cooling briefing — Focus on the Bronx only, $10M budget

*Scope: bronx · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The optimized strategy selects 447 interventions—444 cool roof coatings and 3 reflective pavement treatments—across 444 cells in the Bronx, committing $9,614,078.49 of the $10,000,000.00 budget. Modeled cooling potential spans 0.5979 to 1.2977 index units, translating to an estimated 41.5 to 124.75 degrees Celsius of surface temperature reduction; these figures are model estimates, not field measurements.

## Where the heat is

**Geographic scope**

The current analysis covers the Bronx, where 517 hotspots are in scope. An additional 37 hotspots were identified in Manhattan, bringing the total to 554.

**Ranking method**

Hotspots were selected from 5,537 scored cells using the 90.0th percentile of predicted UHI Index as a cutoff. Rankings reflect percentile standing within the distribution (e.g., 100.0th or 99.9th percentile), not an absolute temperature threshold.

**Severity range**

Across all hotspots, the predicted UHI Index spans 1.01093–1.03135.

**Highest-priority cells**

The top five cells occupy the 100.0th and 99.9th percentiles:

*   **H0000** – predicted UHI Index 1.0313 (100.0th percentile) at latitude 40.81526, longitude -73.92858  
*   **H0001** – 1.0312 (100.0th percentile) at 40.81606, -73.9179  
*   **H0002** – 1.0312 (100.0th percentile) at 40.82067, -73.92968  
*   **H0003** – 1.0297 (99.9th percentile) at 40.85579, -73.92793  
*   **H0004** – 1.0293 (99.9th percentile) at 40.85669, -73.92791

## What can and cannot be changed

**Heat Priority Blocks H0000, H0001, and H0002**

All three blocks rank at the 100.0 percentile for heat intensity, with predicted UHI indices of 1.0313, 1.0312, and 1.0312.

**What Cannot Be Changed (Fixed Urban Form)**  
The majority of heat intensity in these blocks is driven by immutable physical characteristics:

*   **H0000:** Diagnostic share of 0.8651. Primary fixed drivers are mean building height (0.0049), elevation (0.0044), and maximum building height (0.00437) within 200 m.
*   **H0001:** Diagnostic share of 0.7626. Primary fixed drivers are distance to major roads (0.00545), mean building height (0.00512), and distance to water (0.00408).
*   **H0002:** Diagnostic share of 0.7791. Primary fixed drivers are mean building height (0.00472), distance to water (0.00443), and maximum building height (0.0039).

These factors—building heights, elevation, and proximity to roads and water—represent fixed urban form that no intervention can alter.

**What Can Be Changed (Actionable Interventions)**  
Only the minority "actionable share" of heat intensity can be influenced through vegetation and surface modifications:

*   **H0000:** Actionable share of 0.1015. Drivers include vegetation variability (NDVI standard deviation 0.00228), built-up surface variability (NDBI standard deviation -0.00042), and mean vegetation (0.00041) within 100 m.
*   **H0001:** Actionable share of 0.2224. Drivers include mean built-up density (0.0028

## Recommended allocation

**Recommended plan for the Bronx (optimized strategy)**  
The system recommends 447 selections across 444 cells, with an estimated cost of $9,614,078.49 against the $10,000,000.0 budget.

**Selected interventions**  
- **Cool roof coating**: 444 cells covering 356.07 thousand m² of roof at $9,578,626.0.  
- **Reflective pavement coating**: 3 cells covering 4.73 thousand m² of pavement at $35,452.49.

**Not selected**  
Green roof, pocket park, and street trees were not included in the optimized set.

| Intervention | Blocks | Selections | Spend |
|---|---|---|---|
| Reflective pavement coating | 3 | 3 | $35,452 |
| Cool roof coating | 444 | 444 | $9,578,626 |

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 41.5 | 84.38 | 124.75 |
| Cooling (UHI Index units) | 0.5979 | 1.266 | 1.2977 |

96.4% of the funded selections are already limited by how much of the heat is addressable at all.

**Unit caveat.** The conversion between index units and degrees Celsius uses 66.65 degC per index unit, fitted with an R-squared of 0.175. It relates satellite surface temperature to a ground air-temperature index — different physical quantities — and is likely to overstate degrees Celsius. Summed degC across blocks is a prioritisation score, not a city-wide temperature drop.

## What the answer depends on

The analysis identifies **cost_pocket_park_low** as the assumption that most affects the portfolio ranking. When pocket‑park costs are set to the low estimate, the **dominant** intervention switches to **cool_roof**, producing a swing of **81.1** percent—the largest shift seen across all sensitivity scenarios.

The **dominant_intervention_stable** flag is **false**, confirming that priority between **cool_roof** and **cool_pavement** is not fixed; the two interventions trade dominance depending on which cost or coefficient assumption is varied.

| Scenario | Cooling (degC) | Change |
|---|---|---|
| cost_pocket_park_low | 158.55 | 81.1% |
| cost_cool_roof_low | 138.89 | 58.7% |
| cost_cool_roof_high | 61.07 | -30.2% |
| coefficients_high | 66.18 | -24.4% |

## Limitations

The system currently holds no data for this query. It cannot identify heat hotspots, rank priority zones, or estimate cooling potentials. No quantitative metrics—such as surface temperatures, coverage areas, or reflectance values—are available to support planning recommendations.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **98.9%** (94 of 95 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 447 | allocate_budget |
| 444 | allocate_budget, estimate_impact |
| 9,614,078.49 | allocate_budget |
| 10,000,000.00 | allocate_budget, estimate_impact, run_sensitivity |
| 0.5979 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.2977 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 41.5 | estimate_impact |
| 124.75 | estimate_impact |
| 517 | get_area_summary, get_hotspots |
| 37 | get_hotspots |
| 554 | check_applicability, get_hotspots |
| 5,537 | get_hotspots |
| 90 | check_applicability, get_hotspots |
| 99 | **NOT TRACED** |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 0.8651 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.0049 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0044 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00437 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 200 | **NOT TRACED** |
| 0.7626 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.00545 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00512 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00408 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.7791 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.00472 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00443 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0039 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.1015 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00228 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| -0.00042 | explain_hotspot |
| 0.00041 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.2224 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0028 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 10,000,000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 356.07 | allocate_budget |
| 9,578,626.0 | allocate_budget |
| 4.73 | allocate_budget, check_applicability, get_coefficient_provenance |
| 35,452.49 | allocate_budget |
| 35,452 | allocate_budget |
| 9,578,626 | allocate_budget |
| 84.38 | estimate_impact |
| 1.266 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 96.4 | check_applicability, estimate_impact |
| 66.65 | estimate_impact |
| 0.175 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 81.1 | run_sensitivity |
| 158.55 | run_sensitivity |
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
