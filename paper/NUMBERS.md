# NUMBERS.md — every figure in the paper, traced to its source

A paper arguing for traceability with untraceable numbers would refute itself. Every number
below names the file it came from and the command that regenerates it. **Anything that cannot
be traced does not appear in the paper.**

Regenerate everything:

```bash
python -m paper.figures.build_figures     # all six figures
python -m scripts.ablation.analysis       # all ablation tables
```

---

## §V–VI — Ablation results (Tables I, III; Figs 3, 4)

Source of record: `docs/ablation/{scripted,agentic,llm_routed}_{gemini,template}.rescored.json`
Regenerate: `python -m scripts.ablation.rescore && python -m scripts.ablation.analysis`

Arm naming: the condition prefix `agentic_*` is reported as **regex**, because that is what its
routing is. Phase 8's own Limitation 3 was that calling it agentic overstates it.

| Number | Value | Source |
|---|---|---|
| Runs in the three-way ablation | 792 | 6 conditions × 44 queries × 3 repeats; `docs/PHASE9_REPORT.md` §4 |
| Scope fidelity — scripted / regex / llm_routed | 0.00 / 0.88 / 0.75 | rescored JSON, `scope_fidelity`, gemini backend |
| False premise challenged, tag-framed (8 q) | 0.00 / 0.88 / 0.88 | `false_premise_challenged`, split by `ASSERTION_FRAMES` |
| False premise challenged, flat (4 q) | 0.00 / 0.00 / **0.25** | as above |
| Routing accuracy, probing | — / 0.57 / 1.00 | `routing_accuracy`, per band |
| Routing accuracy, adversarial | — / 0.75 / 1.00 | as above |
| Routing accuracy, false premise | — / 0.83 / 1.00 | as above |
| Numeric fidelity, all three arms | 100.0% | `numeric_fidelity_pct`, all bands, both backends |
| Cost per query (gemini) | $0.00595 / $0.00619 / $0.00653 | `cost_usd` mean over ok rows |
| Latency per query (gemini) | 23.1 s / 23.3 s / 29.2 s | `wall_ms` mean over ok rows |
| Tool calls per query | 6.0 / 10.8 / 10.6 | `tool_calls` mean |
| Routing cost in isolation | 3.2 s, $0.0004 | `llm_routed_template` vs `agentic_template` |
| Noise floor, all correctness metrics | **0.0000** | `analysis.noise_floor`, 3 repeats, both live conditions |
| Queries routed differently | 7 of 44 | per-query `routing_accuracy` disagreement, all favouring llm_routed |
| Routing failures | 0 of 132 | `routing_failed` in `llm_routed_gemini.rescored.json` |
| llm_routed_template varying cells | 2 of 432 | `analysis.OUTPUT_METRICS` spread; C3 and A4, citations |

**Caveat carried into the paper:** scope fidelity's ground truth is `parse_scope` — the regex
parser itself — so it is biased toward the regex arm where the two routers disagree about what
a question means. `routing_accuracy` is the unbiased metric. Phase 9 §5.

### §V — the pass-rate saturation argument

These come from an **earlier condition in this project (Phase 8, Claude Haiku arm), not from
the three arms in Table I.** The paper says "a backend" rather than naming it; if the rewrite
names it, it must say it is a different backend from the ablation.

| Number | Value | Source |
|---|---|---|
| Numbers stated per briefing | 77.5 | Phase 8, `agentic_gemini`-era claude arm |
| Per-number fidelity | 97.16% | `docs/PHASE8_REPORT.md` §10 |
| Untraced numbers / total judged | 44 / 1,551 | as above |
| Per-number reliability for a 50% chance of 20 consecutive passes | 99.955% | 0.5^(1/1551), Phase 8 §10 |

---

## §VII — The Midtown case (Fig 5)

| Number | Value | Source |
|---|---|---|
| Model's asserted location | 40.76–40.77 N, 73.98–73.99 W | `docs/agent_runs/live_briefings_baseline/claude-C2.md` |
| Actual top-5 cells | 40.81526–40.85669 N, −73.91790 to −73.92968 W | `get_hotspots(limit=5)`; frozen in Fig 5 code |
| — as rounded in §VII prose | 40.815–40.857 N | rounding of the above; Fig 5 plots the precise values |
| Borough split | latitude 40.800 | `scripts/recommend/config.py: BOROUGH_LAT_SPLIT` |
| **Distance, asserted centre → actual cells** | **7.3–11.3 km** | recomputed in `build_figures.fig5_midtown` |
| Numeric fidelity of the offending briefing | 88.1% | `docs/agent_runs/live_validation.json`, claude/C2 |
| Claude baseline pass rate | 0 of 20 | `live_validation.json` summary |
| Claude baseline mean fidelity | 87.9% | as above |
| Gemini corrected: numbers judged / untraced | 1,944 / 0 | `live_validation_gemini_no_thinking.json` |

**Correction against the Phase 7.1 prose.** That report said the cells sit "roughly 8 to 12 km"
from the asserted location. Recomputed precisely from the stored coordinates it is
**7.3–11.3 km**. The paper uses the recomputed figure.

**This is an existence proof, not a rate.** One observed case, found by reading 44 briefings.
The Phase 9 probe found 0 named misplacements in 15 runs per arm with a different model, which
does not establish absence — the detector is a lower bound that only sees named toponyms.

---

## §III, §VIII — Model benchmark (Table II, Fig 2)

Source: `docs/model_results.json`, `docs/deep_results.json`; tables in `docs/PHASE3_REPORT.md`
§3 and `docs/PHASE4_REPORT.md`.

| Model | Random R² | Spatial R² | Source |
|---|---|---|---|
| Mean predictor | −0.000 | −0.011 | Phase 3 |
| Linear regression | 0.329 | 0.228 | Phase 3 |
| GraphSAGE | 0.525 | 0.235 | Phase 4 |
| CNN (image) | 0.652 | 0.197 | Phase 4 |
| CNN + tabular | 0.727 | 0.405 | Phase 4 |
| Random forest | **0.941** | 0.406 | Phase 3 |
| XGBoost | 0.802 | **0.448** | Phase 3 |
| XGBoost, held-out neighbourhoods | — | 0.271 | Phase 3 |

Largest optimism gap: random forest, **0.941 → 0.406 (−0.535)**.

---

## §VIII — Domain findings

| Number | Value | Source |
|---|---|---|
| Ground-truth readings | 11,229 | `docs/SETUP_REPORT.md` |
| Cells scored | 5,537 | `docs/hotspot_summary.json` |
| Hotspots (top 10% by percentile) | 554 | `docs/hotspot_summary.json` |
| In the Bronx | 517 | as above |
| In Manhattan | 37 | as above |
| Bronx hotspot rate | 14.9% of its 3,476 cells | `docs/hotspot_summary.json` |
| Manhattan hotspot rate | 1.8% of its 2,061 cells | as above |
| **Bronx concentration** | **8.3× the Manhattan rate** | 14.9 / 1.8; counts ratio is 14.0× |
| **Actionable share of attributed heat** | **18.2%** | `docs/impact_results.json: actionable_share` |
| Ceiling binds on funded selections | 96% | `docs/PHASE6_REPORT.md` headline |
| Index→°C conversion | 66.65 °C per index unit, R² = 0.175 | `docs/impact_results.json: conversion` |
| Tree coefficient spread | ×11 (0.07 / 0.3 / 0.8) | `docs/coefficients_table.md` |
| Most influential assumption | `cost_pocket_park_low` | `docs/sensitivity.png`, Phase 6 |
| — its effect on total cooling | +81% vs the central case | `docs/PHASE6_REPORT.md` sensitivity table; `docs/sensitivity_results.json: most_influential` |

**On the "8×" concentration.** It is the ratio of *per-cell hotspot rates* — 14.9% of Bronx
cells against 1.8% of Manhattan cells, **8.3×**. The ratio of raw counts is different (517/37 =
14.0×) because the Bronx has more cells in the study area. The paper must say which it means;
it uses the per-cell rate, which is the one that controls for area.

---

## §III, §V, §IX — Data, protocol and observational basis

Added after a self-audit of every number in `sections/*.tex` against this file found them
missing. The audit script is `scratchpad/audit_numbers.py`; the same discipline the paper
argues for, applied to the paper.

| Number | Value | Source |
|---|---|---|
| Ground-truth collection date | 24 July 2021 | `docs/SETUP_REPORT.md`; `data/raw/uhi_training.csv` |
| Sentinel-2 scene used | 2021-07-31 (7 days after) | `data/processed/cache/s2_scene_choice.json` |
| Landsat scene used | 2021-08-26 | `data/processed/cache/landsat_scene_choice.json` |
| **LST offset from ground truth** | **33 days** | 2021-07-24 → 2021-08-26; the preferred window found no usable scene and the search widened |
| Spatial CV block size | 500 m | `scripts/model/config.py: SPATIAL_BLOCK_SIZE_M` |
| Raster buffer radius | 100 m | `docs/PHASE2_REPORT.md` §2 |
| Study-area plan at \$5M | 254 blocks, \$4,999,822 | `docs/impact_results.json: results.5000000.optimized` |
| Manhattan plan at \$5M | 7 blocks, \$153,370 | `allocate_budget(5e6, borough='manhattan')` |
| False premise, band mean | regex 0.58, llm_routed 0.67 | rescored JSON, `false_premise_challenged`, all 12 queries |

**Rounding note.** Table I prints cost per query to four decimals (0.0060 / 0.0062 / 0.0065);
the measured values are 0.00595 / 0.00619 / 0.00653.

**Derived column.** Table II's *Gap* column is `Random − Spatial`, computed from the two
adjacent columns and not separately measured. Values: linear 0.101, GraphSAGE 0.290,
CNN 0.455, CNN+tabular 0.322, random forest 0.535, XGBoost 0.354.

**Illustrative, not a claim.** The "87 °C for 87.54" example in §IV illustrates how the ledger
indexes rounding precisions. It is not a result and appears in no table.

---

## §VI — Cost–benefit (Fig 6, Table IV)

Source: `docs/impact_results.json: results[budget][strategy]`, fields
`total_cooling_degc_{low,central,high}`. Coefficient citations: `docs/coefficients_table.md`.

The figure plots the low–high literature range as a band. The overlap between strategies at
the optimistic end is the finding, and it is read directly off the stored bounds.

---

## Numbers deliberately NOT used

| Candidate | Why it was cut |
|---|---|
| "roughly 8–12 km" (Phase 7.1 prose) | Superseded by the recomputed 7.3–11.3 km |
| Semantic misuse *rate* | No rate exists; 1 observed case and a 0/15 null probe |
| Any claim that the agentic layer "prevents" hallucination | Guardrails detect on finished text; they do not prevent |
| Phase 8's `query_answered` on the false-premise band | Satisfiable incidentally; Phase 9 §5 |
