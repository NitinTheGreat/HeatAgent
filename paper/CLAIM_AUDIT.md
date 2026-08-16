# CLAIM_AUDIT.md — every claim, its evidence, and its caveat

Use this to police the rewrite. **If a rewritten sentence makes a claim stronger than the
"Claim as stated" column, the rewrite is wrong.** Claims without traceable evidence were cut
and are listed at the end.

Legend — **E** existence proof, not a rate · **S** small sample · **B** metric biased ·
**H** hedge required ("to our knowledge")

---

## Primary claim

| # | Claim as stated | Evidence | Source | Caveat that must travel with it |
|---|---|---|---|---|
| P1 | Number-level provenance grounding is **necessary but not sufficient** | 100% numeric fidelity across 792 runs, and a briefing at that fidelity placing Bronx hotspots in Midtown | Phase 7.1 §7; `live_validation.json`; Fig 5 | **E** — one observed case |
| P2 | The offending briefing was 7–11 km wrong | Recomputed from stored top-5 coordinates vs the asserted box centre | `build_figures.fig5_midtown` | Distance depends on which point in the asserted box is measured from; we use its centre |
| P3 | The guardrail caught it only incidentally | The invented **coordinates** failed to trace; the borough/landmark claim contains no number and was never checked | Phase 7.1 §7 | Counterfactual ("had it stopped, nothing would object") is an argument from the check's construction, not an experiment |
| P4 | Numbers are the easy part to verify | Numeric fidelity 100% for all three arms, every band, both backends | Table I; `analysis_summary.json` | — |

**P3 is the one to watch in rewriting.** It is a claim about what the checks *can* detect,
justified by their definitions. It is not a measured miss rate. Do not let it become
"the guardrails usually miss this".

---

## Secondary claim — the ablation

| # | Claim as stated | Evidence | Source | Caveat |
|---|---|---|---|---|
| S1 | No routing → any routing is a **large** gain | Scope fidelity 0.00 → 0.88; control answers wrong geography on every scope-bearing query | Table I; Phase 9 §5 | **S** — 7 scoped queries |
| S2 | Keyword → meaning routing is **real, one-directional, small** | 7 of 44 queries route differently, all favouring the model, none the rules | Phase 9 §5 | **S** |
| S3 | Routing accuracy 0.57 → 1.00 (probing), 0.75 → 1.00 (adversarial) | Per-band `routing_accuracy` | `analysis.md` | Judged against pre-registered correct routing |
| S4 | On flat false premises: rules 0.00, model 0.25 | 4 flat queries × 3 repeats × arm | Fig 4 | **S** — 4 queries. 0.25 is an improvement, **not** a solution |
| S5 | The two routed arms tie where rules already work | 1.00 vs 1.00 on straightforward, scoped, comparative | Table I | — |
| S6 | LLM routing costs +25% latency, +5.5% cost | 23.3→29.2 s; $0.00619→$0.00653 | Table I | Single provider, single day of measurement |
| S7 | Routing alone costs 3.2 s and $0.0004 | `llm_routed_template` vs `agentic_template` | Phase 9 §5(c) | — |
| S8 | A model in the routing seat costs reproducibility even with a deterministic generator | 2 of 432 output cells varied | Phase 9 §4 | Small effect; stated as non-zero, not as large |
| S9 | Anti-fabrication is architectural, not agentic | 100% fidelity including the arm with no agents | Table I | — |

**S4 is the headline of Fig 4 and the most over-claimable number in the paper.** The correct
reading is "detects one in four, where rules detect none". Not "solves false premises".

---

## Methodology claims

| # | Claim as stated | Evidence | Source | Caveat |
|---|---|---|---|---|
| M1 | Pass rate saturates and is unusable | ~78 numbers/briefing; 97.2% per-number fidelity still fails nearly every briefing; ~99.96% needed for 20 consecutive | Phase 8 §10 | Arithmetic on measured counts |
| M2 | Verbosity confounds pass rate | Backends differ ~3× in numbers stated | Phase 7.1 §5 | — |
| M3 | Lenient refusal flatters the control to 1.00 | Scripted arm scores 1.00 on "contains a refusal" | Phase 8 §4c | — |
| M4 | Noise floor is exactly zero on every correctness metric | 3 repeats, all six conditions | Phase 9 §4 | Variation exists, but only in how many numbers are stated |
| M5 | Random splitting inflates $R^2$, worst for flexible models | RF 0.941 → 0.406 | Table II | — |
| M6 | Model ranking is not preserved between protocols | RF beats XGBoost on random, loses on spatial | Table II | — |

---

## Domain claims

| # | Claim as stated | Evidence | Source | Caveat |
|---|---|---|---|---|
| D1 | 18.2% actionable ceiling | `actionable_share` | `impact_results.json` | Attribution-based; a property of the model's SHAP decomposition, not a physical measurement |
| D2 | Ceiling binds on 96% of funded selections | Phase 6 headline | `PHASE6_REPORT.md` | — |
| D3 | 8.3× Bronx concentration | 14.9% of Bronx cells vs 1.8% of Manhattan cells | `hotspot_summary.json` | **Must say "per-cell rate"** — the count ratio is 14.0× |
| D4 | The coefficient library decides the plan, not the optimiser | Sensitivity names `cost_pocket_park_low` dominant; strategy bands overlap | Phase 6; Fig 6 | — |
| D5 | Tree coefficient spans ×11 | 0.07 / 0.3 / 0.8 | `coefficients_table.md` | Best-matched source gives the **smallest** value |

---

## Novelty claims — all require the hedge

| # | Claim | Required form |
|---|---|---|
| N1 | First ablation of an LLM orchestration layer in urban climate decision support holding tools, provenance, guardrails and generator fixed | **H** — "To our knowledge…" (present in §I) |

We do **not** claim to be the first agentic UHI system, the first closed-loop mitigation
planner, or the first to use provenance grounding. Those claims were considered and cut.

---

## Claims CUT for want of evidence

| Claim considered | Why it was cut |
|---|---|
| "First agentic framework for closed-loop UHI mitigation planning" | Phases 8–9 measured the agentic contribution and found it partial; the claim is also unverifiable as a priority claim |
| "The system prevents hallucination" | Guardrails run on finished text. They **detect**. Nothing prevents |
| "Semantic misuse occurs at rate X" | No rate exists — 1 observed case, and a null probe of 0/15 per arm with a different model |
| "LLM routing solves false-premise detection" | 0.25 on flat assertions |
| "The agentic layer improves answer quality" | No prose-quality measurement was made, automated or human |
| "Cooling of N °C will be achieved" | Estimates are literature transfers; nothing deployed or measured |
| "8× Bronx concentration" (unqualified) | Ambiguous between the count ratio (14.0×) and the per-cell rate ratio (8.3×); only the qualified form is used |
| "Our spatial CV protocol is novel" | It is standard practice \cite{roberts2017crossvalidation}; the *result* is the contribution, not the method |
| "The LLM router chooses the control flow" | It chooses parameters. The graph is fixed code — stated as a limitation instead |

---

## Standing rules for the rewrite

1. Every number in the prose must appear in `NUMBERS.md`.
2. Every citation must be in `refs.bib`; see `UNVERIFIED_CITATIONS.md` for what was excluded.
3. **E**-flagged claims say "we observed", never "occurs in X% of cases".
4. **S**-flagged claims name the sample size in the same sentence.
5. **B**-flagged metrics (scope fidelity across routers) are not compared across arms.
6. **H**-flagged claims keep "to our knowledge".
7. If a sentence needs a number that is not measured, cut the sentence.
