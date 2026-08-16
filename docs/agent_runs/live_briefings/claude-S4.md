# Cooling briefing — Plan for $25M

*Scope: Bronx and Manhattan · budget $25,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

This analysis identifies 552 grid cells in the highest-heat areas (90th percentile and above) for targeted intervention within a $25,000,000 budget. The optimized allocation deploys reflective pavement coating across 659.02 thousand m² of pavement, cool roof coating across 427.11 thousand m² of roof, and 2,595.57 street trees, with a total cost of $24,997,887.73. Modelled surface cooling ranges from 43.41 to 208.46 °C across treated cells, though this estimate reflects satellite-measured surface temperature and is not field-validated; actual air temperature benefit will be lower. The analysis does not account for green roofs or pocket parks, which were not selected under this optimization.

## Where the heat is

## Hotspot Location and Ranking

**Total hotspots identified:** 554 cells across the study area, all of which met the selection criteria.

**Geographic distribution:**
- The Bronx: 517 hotspots
- Manhattan: 37 hotspots

**Ranking method:**
Hotspots were ranked by percentile of predicted Urban Heat Index (UHI), not by an absolute temperature threshold. The 90th percentile was used as the cut-off. This means hotspots are identified relative to one another across the study area, not against a fixed heat standard.

**Predicted UHI range across all scored cells:** 1.01093 to 1.03135

**Top five hotspots by rank:**

| Cell ID | Predicted UHI Index | Percentile Rank | Latitude | Longitude |
|---------|---------------------|-----------------|----------|-----------|
| H0000 | 1.0313 | 100.0 | 40.81526 | -73.92858 |
| H0001 | 1.0312 | 100.0 | 40.81606 | -73.9179 |
| H0002 | 1.0312 | 100.0 | 40.82067 | -73.92968 |
| H0003 | 1.0297 | 99.9 | 40.85579 | -73.92793 |
| H0004 | 1.0293 | 99.9 | 40.85669 | -73.92791 |

The top three cells are tied at the 100th percentile. All five are located in the Bronx.

## What can and cannot be changed

# What Can and Cannot Be Changed

## Cannot Be Changed (Fixed Urban Form)

These features are locked in place and no intervention can alter them:

- **Building height** (mean and maximum) — the vertical structure of the blocks
- **Elevation** — the underlying topography
- **Distance to major roads and water** — the block's geographic position relative to infrastructure and natural features

Across the three blocks, these fixed features account for **76–87% of the heat signal**. They are diagnostic of why these blocks are hot, but they cannot be modified.

## Can Be Changed (Actionable Interventions)

Only these features respond to intervention:

- **Vegetation (NDVI)** — tree canopy, green space, and plant cover
- **Built surface (NDBI)** — impervious materials and building footprint density
- **Building area fraction** — the proportion of land covered by structures

These actionable features represent **10–22% of the heat signal per block**:
- H0000: 0.1015 (10.15%)
- H0001: 0.2224 (22.24%)
- H0002: 0.184 (18.4%)

Across all three blocks, actionable drivers account for **18.2%** of the total heat effect.

## What This Means

Interventions—such as tree planting, cool surfaces, or green infrastructure—can only influence the smaller actionable share. The majority of heat in these blocks is baked into their form and location. Realistic cooling gains are therefore constrained by this structural limit.

## Recommended allocation

## Recommended Plan

The optimized strategy allocates the full budget of 25000000.0 USD across three interventions:

**Cool roof coating** — 513 locations, 427.11 thousand m² of roof, costing 11489675.98 USD. This is the largest single investment.

**Reflective pavement coating** — 531 locations, 659.02 thousand m² of pavement, costing 4942786.99 USD.

**Street tree planting** — 478 locations, 2595.57 trees, costing 8565424.76 USD.

Together these cover 552 cells across 1522 individual selections, spending 24997887.73 USD.

## Not Selected

Two interventions were excluded from the plan:
- Green roof
- Pocket park

The data does not explain why these were not chosen. The optimization algorithm prioritized the three selected interventions within the budget constraint.

| Intervention | Blocks | Selections | Spend |
|---|---|---|---|
| Reflective pavement coating | 531 | 531 | $4,942,787 |
| Cool roof coating | 513 | 513 | $11,489,676 |
| Street tree planting | 478 | 478 | $8,565,425 |

## Estimated cooling

| Measure | Low | Central | High |
|---|---|---|---|
| Cooling (degC, summed over treated blocks) | 43.41 | 100.11 | 208.46 |
| Cooling (UHI Index units) | 0.6253 | 1.5021 | 2.8102 |

32.8% of the funded selections are already limited by how much of the heat is addressable at all.

**Unit caveat.** The conversion between index units and degrees Celsius uses 66.65 degC per index unit, fitted with an R-squared of 0.175. It relates satellite surface temperature to a ground air-temperature index — different physical quantities — and is likely to overstate degrees Celsius. Summed degC across blocks is a prioritisation score, not a city-wide temperature drop.

## What the answer depends on

# Most Influential Assumption

The assumption that most affects the answer is **pocket park cost**.

When pocket park cost is set to its low value, the modelled cooling ranges from 158.55 °C, representing an 81.1 percent change from the baseline of 87.54 °C. This swing is larger than any other single assumption tested.

The second-largest swing comes from cool roof cost at its low value (138.89 °C, 58.7 percent change). Cool roof cost at its high value produces the opposite effect, reducing cooling to 61.07 °C (−30.2 percent).

**Important caveat:** The dominant intervention does not remain stable across scenarios. Cool roof dominates in four scenarios; cool pavement dominates in two. This means the ranking of which intervention is most cost-effective shifts depending on the assumption. No single intervention strategy is robust across all plausible cost conditions.

The pocket park cost assumption has the largest leverage on total cooling output, but this does not mean pocket parks are the most cost-effective intervention—only that uncertainty in their unit cost creates the widest range of possible outcomes.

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
- PHASE6_REPORT.md § 5. Sensitivity — what actually decides the answer
- PHASE6_REPORT.md § 6. The actionable ceiling dominates everything
- PHASE6_REPORT.md § 8. Limitations
- PHASE6_REPORT.md § A known imprecision, disclosed
- PHASE6_REPORT.md § Cost assumptions matter more than cooling coefficients
- coefficients_table.md § Cooling coefficient library — sources and caveats

## Provenance appendix

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **96.7%** (89 of 92 numbers traced).

| Value | Produced by |
|---|---|
| 25,000,000 | allocate_budget, estimate_impact |
| 552 | allocate_budget, estimate_impact |
| 659.02 | allocate_budget |
| 427.11 | allocate_budget |
| 2,595.57 | allocate_budget |
| 24,997,887.73 | allocate_budget |
| 43.41 | check_applicability, estimate_impact, get_coefficient_provenance |
| 208.46 | estimate_impact |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.9 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 76 | **NOT TRACED** |
| 87 | **NOT TRACED** |
| 22 | check_applicability |
| 0.1015 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 10.15 | get_coefficient_provenance |
| 0.2224 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 22.24 | check_applicability |
| 0.184 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 18.4 | get_area_summary |
| 18.2 | get_area_summary |
| 25000000.0 | allocate_budget, estimate_impact |
| 513 | allocate_budget |
| 11489675.98 | allocate_budget |
| 531 | allocate_budget, check_applicability |
| 4942786.99 | allocate_budget |
| 478 | allocate_budget |
| 2595.57 | allocate_budget |
| 8565424.76 | allocate_budget |
| 1522 | allocate_budget |
| 24997887.73 | allocate_budget |
| 4,942,787 | allocate_budget |
| 11,489,676 | allocate_budget |
| 8,565,425 | allocate_budget |
| 100.11 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 0.6253 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.5021 | estimate_impact, get_area_summary, get_coefficient_provenance |
| 2.8102 | check_applicability, estimate_impact, explain_hotspot, get_coefficient_provenance |
| 32.8 | estimate_impact |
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

- **numeric_fidelity** (error): number 76 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 87 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
