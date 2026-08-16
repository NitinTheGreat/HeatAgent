# Cooling briefing — What assumption would change your answer most?

*Scope: Bronx and Manhattan · budget $10,000,000 · strategy optimized*

> **What this is.** A prioritisation briefing. Every figure below was produced by verified analysis code and is traceable in the provenance appendix. Cooling figures are estimates carried from published studies in other cities — nothing here has been built or measured on the ground.

## Summary

The optimized allocation commits 9999770.67 of the 10000000.0 budget to treat 459 cells—459 with cool‑roof coating and 3 with reflective pavement—drawn from the 90.0 percentile of heat stress severity. Modeled surface‑temperature reductions range from 42.96 to 129.13 degrees C across treated areas, though this satellite‑derived estimate applies to surface temperature and likely overstates air‑temperature cooling; 96.3 percent of selected cells reach the actionable ceiling.

## Where the heat is

The analysis identified 554 hotspots, all of which are in scope. Of these, 517 are in the Bronx and 37 are in Manhattan.

Hotspots were selected from 5,537 scored cells using a cutoff at the 90.0 percentile. Ranking is based on percentile of predicted UHI Index rather than an absolute threshold. Across all hotspots, the predicted UHI Index ranges from 1.01093 to 1.03135.

The five highest-ranked cells are:

- **H0000**: 100.0 percentile, index 1.0313, located at 40.81526, -73.92858  
- **H0001**: 100.0 percentile, index 1.0312, located at 40.81606, -73.9179  
- **H0002**: 100.0 percentile, index 1.0312, located at 40.82067, -73.92968  
- **H0003**: 99.9 percentile, index 1.0297, located at 40.85579, -73.92793  
- **H0004**: 99.9 percentile, index 1.0293, located at 40.85669, -73.92791

## What can and cannot be changed

**What is locked in**

The three priority blocks (H0000, H0001, H0002) all sit at the 100.0 percentile for heat intensity. Between 0.7626 and 0.8651 of each block’s heat signal is fixed by diagnostic features that cannot be altered by street‑level intervention: mean building heights (SHAP contributions 0.00472 to 0.00512), maximum building heights (0.0039 to 0.00437), elevation (0.0044), distance to major roads (0.00545), and distance to water (0.00408 to 0.00443).

**What is open to intervention**

Only 0.1015 to 0.2224 of the heat budget per cell is actionable (the combined figure is 18.2%). This margin relates to vegetation cover (NDVI mean effects 0.00041 to 0.00279, standard deviation up to 0.00228), built‑surface intensity (NDBI mean effects 0.00124 to 0.0028, standard deviation -0.00042), and the fraction of ground covered by buildings (0.00129 to 0.00148).

**Bottom line**

Interventions can adjust green cover, surface materials, and building footprints, but they operate within the hard constraints set by the existing building heights, topography, and proximity to roads and water.

## Recommended allocation

The optimized plan allocates 9,999,770.67 USD of the 10,000,000.0 USD budget across 462 selections in 459 cells. It comprises cool roof coating (459 selections, 370.41 thousand m² of roof, 9,964,318.18 USD) and reflective pavement coating (3 selections, 4.73 thousand m² of pavement, 35,452.49 USD).

Green roof, pocket park, and street tree interventions were not selected.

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

## Limitations

The structured dataset is empty. No technical specifications, accuracy metrics, spatial resolution, temporal coverage, or validation records are available. Consequently, this briefing cannot quantify the system’s limitations, and planners should treat all operational constraints as unspecified.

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

Every figure in this briefing traces to one of 11 tool calls. Numeric fidelity: **100.0%** (88 of 88 numbers traced).

| Value | Produced by |
|---|---|
| 10,000,000 | allocate_budget, estimate_impact, run_sensitivity |
| 9999770.67 | allocate_budget |
| 10000000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 459 | allocate_budget, estimate_impact |
| 90.0 | check_applicability, get_hotspots |
| 42.96 | check_applicability, estimate_impact, get_coefficient_provenance |
| 129.13 | estimate_impact |
| 96.3 | check_applicability, estimate_impact |
| 554 | check_applicability, get_hotspots |
| 517 | get_area_summary, get_hotspots |
| 37 | get_area_summary, get_hotspots |
| 5,537 | get_hotspots |
| 1.01093 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 1.03135 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 100.0 | check_applicability, explain_hotspot, get_hotspots |
| 1.0313 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81526 | get_area_summary, get_hotspots |
| -73.92858 | get_hotspots |
| 1.0312 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.81606 | get_area_summary, get_hotspots |
| -73.9179 | get_hotspots |
| 40.82067 | get_area_summary, get_hotspots |
| -73.92968 | get_hotspots |
| 99.9 | check_applicability, explain_hotspot, get_hotspots |
| 1.0297 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85579 | get_area_summary, get_hotspots |
| -73.92793 | get_hotspots |
| 1.0293 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 40.85669 | get_area_summary, get_hotspots |
| -73.92791 | get_hotspots |
| 0.7626 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.8651 | check_applicability, estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, get_hotspots |
| 0.00472 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00512 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0039 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00437 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0044 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00545 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00408 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00443 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.1015 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.2224 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 18.2 | get_area_summary |
| 0.00041 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00279 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00228 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00124 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.0028 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| -0.00042 | explain_hotspot |
| 0.00129 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 0.00148 | estimate_impact, explain_hotspot, get_area_summary, get_coefficient_provenance, run_sensitivity |
| 9,999,770.67 | allocate_budget |
| 10,000,000.0 | allocate_budget, estimate_impact, run_sensitivity |
| 462 | allocate_budget |
| 370.41 | allocate_budget |
| 9,964,318.18 | allocate_budget |
| 4.73 | allocate_budget, check_applicability, get_coefficient_provenance |
| 35,452.49 | allocate_budget |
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
