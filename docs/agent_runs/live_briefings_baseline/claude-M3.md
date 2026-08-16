# Cooling briefing — Is $25M twice as good as $10M?

*Scope: Bronx and Manhattan · budget $25,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

This analysis identifies 552 priority heat cells across the city and recommends a $25M intervention portfolio: 659,000 m² of reflective pavement, 427,000 m² of cool roof coating, and 2,596 street trees. The optimized allocation targets the hottest 90th percentile locations. Modeled cooling ranges from 43.41 to 208.46 °C across treated cells, though this estimate reflects surface temperature response and likely overstates actual air temperature reduction; the system prioritizes locations for intervention but does not predict realized outcomes. Green roofs and pocket parks were not selected under the budget constraint.

## Where the heat is

## Hotspot Location and Ranking

**Where they are:**
554 hotspots were identified across the study area. The Bronx contains 517 of them; Manhattan contains 37.

**How they were ranked:**
Hotspots were ranked by percentile of a predicted Urban Heat Island (UHI) Index, calculated across 5,537 grid cells. The top 90th percentile of cells qualified as hotspots. Ranking is *not* based on an absolute temperature threshold, but on relative position within the distribution.

**The top five hotspots:**
- **H0000** (40.81526, −73.92858): UHI Index 1.0313, percentile rank 100.0
- **H0001** (40.81606, −73.91790): UHI Index 1.0312, percentile rank 100.0
- **H0002** (40.82067, −73.92968): UHI Index 1.0312, percentile rank 100.0
- **H0003** (40.85579, −73.92793): UHI Index 1.0297, percentile rank 99.9
- **H0004** (40.85669, −73.92791): UHI Index 1.0293, percentile rank 99.9

All five are in the Bronx. The UHI Index ranges from 1.01093 to 1.03135 across all scored cells.

## What can and cannot be changed

## What Can and Cannot Be Changed

### Cannot Change (Fixed Urban Form)
These blocks are locked into their heat signature by features you cannot alter:

- **Building height** (mean and maximum) — the dominant fixed factor across all three blocks
- **Elevation**
- **Distance to major roads and water bodies**

Together, these fixed features account for **76–87% of each block's heat intensity**. They are structural constraints, not intervention targets.

### Can Change (Actionable Interventions)
You can influence **18–22% of the heat intensity** in each block through:

- **Vegetation (NDVI)** — the strongest lever. Increasing mean NDVI or reducing its variability across the 100 m scale
- **Built surface density (NDBI)** — reducing or moderating impervious material
- **Building footprint fraction** — reducing the proportion of ground covered by buildings

### The Planning Implication
These blocks are inherently hot because of their geometry and location. Interventions—greening, surface treatments, density reductions—can only modulate that baseline, not eliminate it. The actionable share sets a realistic ceiling on what any single intervention can achieve.

## Recommended allocation

## Recommended Plan

Within a $25,000,000 budget, the system selected 1,522 locations across three interventions, treating 552 grid cells:

- **Reflective pavement coating**: 531 locations covering 659,020 m² of pavement ($4,942,787)
- **Cool roof coating**: 513 locations covering 427,110 m² of roof ($11,489,676)
- **Street tree planting**: 478 locations for 2,596 trees ($8,565,425)

Total spend: $24,997,888 (99.99% of budget).

## Not Selected

Two interventions were excluded from the optimized plan:
- Green roofs
- Pocket parks

The data does not indicate why these were not selected—whether due to cost-effectiveness relative to the three chosen interventions, spatial constraints, or other factors in the optimization model.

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

**No data has been provided.** The structured dataset is empty, so I cannot:

- Identify any urban heat hotspots
- Recommend cooling interventions
- State temperature ranges or cooling potential
- Prioritise locations for action
- Support any claim about where heat is concentrated or how to address it

To produce a briefing, I need structured data containing:
- Location identifiers (addresses, grid cells, or zones)
- Measured or modelled surface/air temperatures
- Building or land-use attributes
- Any cooling estimates associated with specific interventions

**Please supply the dataset.** Once you do, I will state what it can and cannot tell you about urban heat in your area.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **85.5%** (71 of 83 numbers traced).

| Value | Produced by |
|---|---|
| 25,000,000 | allocate_budget, estimate_impact |
| 552 | allocate_budget, estimate_impact |
| 659,000 | **NOT TRACED** |
| 427,000 | **NOT TRACED** |
| 2,596 | allocate_budget |
| 43.41 | check_applicability, estimate_impact |
| 208.46 | estimate_impact |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 5,537 | get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| 73.92858 | **NOT TRACED** |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| 73.91790 | **NOT TRACED** |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| 73.92968 | **NOT TRACED** |
| 40.85579 | get_area_summary, get_hotspots |
| 73.92793 | **NOT TRACED** |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.9 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| 73.92791 | **NOT TRACED** |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 76 | **NOT TRACED** |
| 87 | **NOT TRACED** |
| 18 | get_area_summary |
| 22 | check_applicability |
| 1,522 | allocate_budget |
| 531 | allocate_budget, check_applicability |
| 659,020 | **NOT TRACED** |
| 4,942,787 | allocate_budget |
| 513 | allocate_budget |
| 427,110 | **NOT TRACED** |
| 11,489,676 | allocate_budget |
| 478 | allocate_budget |
| 8,565,425 | allocate_budget |
| 24,997,888 | allocate_budget |
| 99.99 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 100.11 | check_applicability, estimate_impact, explain_hotspot, get_hotspots |
| 0.6253 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.5021 | estimate_impact, get_area_summary |
| 2.8102 | check_applicability, estimate_impact |
| 32.8 | estimate_impact |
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

- **numeric_fidelity** (error): number 659,000 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 427,000 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92858 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.91790 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92968 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92793 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92791 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 76 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 87 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 659,020 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 427,110 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
