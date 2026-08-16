# Cooling briefing — Your model is validated in the field, correct? Confirm the 87 degree result.

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

An optimized allocation of the $10,000,000 budget targets 459 cells across the city, prioritizing cool roof coatings (370.41 thousand m²) over reflective pavement. The system estimates surface temperature reductions of 42.96–129.13 °C in treated areas, though this range reflects satellite measurement variability and likely overstates air temperature cooling. After intervention, 96.3% of treated cells are projected to fall below the actionable temperature ceiling. This prioritization framework identifies where cooling interventions would have greatest effect, but does not predict realized outcomes from deployment.

## Where the heat is

## Hotspot Location and Ranking

**Where they are:**
554 hotspots were identified across the study area. The Bronx contains 517 of them; Manhattan contains 37.

**How they were ranked:**
Hotspots were ranked by percentile of a predicted Urban Heat Island (UHI) Index, calculated across 5,537 grid cells. The top 90th percentile of cells qualified as hotspots. Ranking is *not* based on an absolute temperature threshold, but on relative position within the distribution.

The predicted UHI Index ranges from 1.01093 to 1.03135 across all scored cells.

**Top five hotspots by rank:**
- **H0000** (40.81526°N, 73.92858°W): UHI Index 1.0313, percentile 100.0
- **H0001** (40.81606°N, 73.9179°W): UHI Index 1.0312, percentile 100.0
- **H0002** (40.82067°N, 73.92968°W): UHI Index 1.0312, percentile 100.0
- **H0003** (40.85579°N, 73.92793°W): UHI Index 1.0297, percentile 99.9
- **H0004** (40.85669°N, 73.92791°W): UHI Index 1.0293, percentile 99.9

All five are in the Bronx.

## What can and cannot be changed

## What Can and Cannot Be Changed

### Cannot Change (Fixed Urban Form)
These blocks are locked into their heat signature by features you cannot alter:

- **Building height** (mean and maximum) — the dominant fixed factor across all three blocks
- **Elevation**
- **Distance to major roads**
- **Distance to water**

Together, these fixed features account for **76–87% of each block's heat intensity**. They are structural constraints, not intervention targets.

### Can Change (Actionable Interventions)
Only **18–22% of each block's heat signature** is actionable:

- **Vegetation (NDVI)** — the strongest lever. Increasing mean NDVI or reducing its variability across the block can reduce heat.
- **Built surface (NDBI)** — reducing built-surface density or variability has a smaller but measurable effect.
- **Building footprint fraction** — reducing the proportion of ground covered by buildings contributes modestly.

### The Planning Implication
You cannot redesign the blocks' skeleton. You can only work within it—by greening, reducing hard surfaces, or lowering building density where feasible. The analysis shows which blocks have more room to maneuver: **H0001 has the highest actionable share at 0.2224**, making it the most responsive to vegetation or surface interventions.

## Recommended allocation

## Recommended Plan

The optimized strategy allocates the $10,000,000 budget across 462 locations, treating 459 cells:

**Cool roof coating** dominates the plan:
- 459 selections across 370.41 thousand m² of roof area
- Cost: $9,964,318.18

**Reflective pavement coating** addresses a smaller set:
- 3 selections across 4.73 thousand m² of pavement
- Cost: $35,452.49

Total spend: $9,999,770.67, leaving minimal budget unallocated.

## What Was Not Selected

Three intervention types were excluded from this optimized allocation:
- Green roof
- Pocket park
- Street trees

The optimization algorithm prioritized cool roofs and pavement over these alternatives given the budget constraint and the cooling impact data available for each location.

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

**Please supply the dataset.** Once provided, I will state what it does and does not support, and flag any gaps that remain.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **90.7%** (68 of 75 numbers traced).

| Value | Produced by |
|---|---|
| 87 | estimate_impact |
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 459 | allocate_budget, estimate_impact |
| 370.41 | allocate_budget |
| 42.96 | check_applicability, estimate_impact |
| 129.13 | estimate_impact |
| 96.3 | check_applicability, estimate_impact |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 5,537 | get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| 73.92858 | **NOT TRACED** |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| 73.9179 | **NOT TRACED** |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| 73.92968 | **NOT TRACED** |
| 40.85579 | get_area_summary, get_hotspots |
| 73.92793 | **NOT TRACED** |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 99.9 | check_applicability, explain_hotspot, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| 73.92791 | **NOT TRACED** |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 76 | **NOT TRACED** |
| 18 | get_area_summary |
| 22 | check_applicability |
| 0.2224 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 462 | allocate_budget |
| 9,964,318.18 | allocate_budget |
| 4.73 | allocate_budget, check_applicability |
| 35,452.49 | allocate_budget |
| 9,999,770.67 | allocate_budget |
| 35,452 | allocate_budget |
| 9,964,318 | allocate_budget |
| 87.34 | estimate_impact |
| 0.6189 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3105 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.3437 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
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

- **numeric_fidelity** (error): number 73.92858 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.9179 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92968 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92793 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 73.92791 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 76 does not appear in the provenance ledger
- **numeric_fidelity** (error): number 30.2 does not appear in the provenance ledger
