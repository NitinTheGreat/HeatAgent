# HeatAgent — Phase 7 Report: Agentic Orchestration

**Scope:** the orchestration layer that coordinates the verified Phase 3–6 pipeline and
produces planner-facing output. It computes nothing itself.

> ### The governing principle
> **Agents orchestrate. Agents do not compute.** Every number in every agent output
> originates in deterministic pipeline code, reached through a recorded tool call. Agents
> choose *which* tools to call and *how to explain* the result. They have no path to a
> figure the pipeline did not produce — and that is enforced structurally, not by
> instruction.

> ### Headline
> The provenance ledger and guardrails are the contribution, not the prose. The clearest
> evidence they do real work: **the numeric-fidelity check caught a genuine violation in my
> own agent code** — an agent multiplying `0.182 × 100` instead of reading the value from a
> tool. That is exactly the forbidden pattern, and the check found it unprompted.

---

## 1. Architecture

```
query
  │
  ▼
ORCHESTRATOR ── rule-based scope parse (budget, borough, strategy, intent)
  │
  ▼
DATA ──► DIAGNOSIS ──► PLANNING ──► IMPACT ──► REPORT ──► guardrails ──► briefing
                   └────────────────────► (skips planning for pure "explain" queries)
```

| Agent | Remit | Tools it may call |
|---|---|---|
| **Orchestrator** | Resolve scope and intent; sequence agents; route | none |
| **Data** | Resolve geographic/budget scope. Does not interpret | `get_hotspots`, `get_area_summary` |
| **Diagnosis** | Why blocks are hot; separate fixed form from actionable levers; surface the ceiling | `explain_hotspot` |
| **Planning** | Screen viability, take the optimiser's allocation as given | `check_applicability`, `allocate_budget`, `get_coefficient_provenance` |
| **Impact** | Estimate cooling and sensitivity; always ranges | `estimate_impact`, `run_sensitivity` |
| **Report** | Compose the briefing; carry every number through unchanged | none |

Built with **LangGraph 1.2.11** as a `StateGraph` with conditional edges.

**Routing is rule-based, deliberately.** Control flow must be identical every run to be
auditable, and a misparse there is far more damaging than clumsy prose. The language model
is used for language, not for control. Observed effect: a planning query runs 5 agents and
11 tool calls; a probing query runs 4 agents and 7, because allocation is skipped when the
question does not need it.

### The tool layer

Eight tools in `scripts/agents/tools.py`. **None contains analysis logic** — each imports
the verified module or reads its output, reshapes it, and records it. Every docstring
states the return units and the caveats that travel with the number. All are independently
callable with no LLM in the loop (`python -m scripts.agents.tools` exercises 11 paths).

Tools fail rather than improvise: asking for a $7M plan returns an error naming the
available budgets instead of interpolating one, because an interpolated allocation would be
a number no optimiser produced.

---

## 2. How "orchestrate, don't compute" is enforced

Four structural barriers, not one instruction:

1. **Agents have no analysis code.** Their state contains structured tool output only.
2. **The template backend cannot generate numbers** — it formats structured data. The LLM
   backend receives only structured data under a system prompt forbidding invented figures.
3. **Every tool call is recorded** with all returned scalars, indexed at multiple rounding
   precisions.
4. **Guardrails audit the finished text** against that ledger before a user sees it.

Barrier 4 is what makes barriers 1–3 verifiable rather than aspirational, and it is why the
violation in §5 was caught.

---

## 3. Provenance design

`scripts/agents/provenance.py` records per call: tool, parameters, timestamp, duration, and
every scalar in the returned structure flattened to a dotted path. Values are indexed at
0–6 decimal places plus thousands-separated form, so prose may legitimately write "87" for
87.34 while remaining traceable.

`contains_value(literal)` returns the source paths for a number, or `[]`. Every briefing
carries a **provenance appendix** mapping each figure to the tool that produced it, and the
ledger is exported as JSON alongside.

On the headline $10M briefing: **41 of 41 numbers traced, 100% fidelity, across 11 tool
calls**. Across the 8 pre-generated dashboard queries: **100% fidelity on every one**.

---

## 4. RAG grounding

`scripts/agents/knowledge.py` indexes this project's own documentation — the coefficient
table and the Phase 2–6 reports — into **71 section-level passages across 6 documents**.

**Retrieval is TF-IDF-weighted term overlap with a phrase bonus, not embeddings.** The
corpus is small and the vocabulary narrow and technical; exact-term matching is both more
reliable here and fully inspectable, with no opaque similarity score and no model dependency
anywhere in the grounding path.

Agents retrieve when they must explain *why*, and carry the citation (`document § heading`)
into the briefing's Grounding section. The reason this matters: a language model knows a
great deal about cool roofs in general. What it cannot know is which coefficient *this*
project used, or which cost figure was flagged as an assumption. Ungrounded but plausible
reasoning is the specific failure this layer prevents.

---

## 5. Guardrails

| Check | Rejects |
|---|---|
| `numeric_fidelity` | any number not in the provenance ledger |
| `range_enforcement` | a cooling magnitude stated without its range |
| `forbidden_claim` | field validation, promised outcomes, claims of elimination |
| `albedo_guard` | justification reasoning from measured reflectivity |

**Development trigger counts** across 50 logged runs: `forbidden_claim` 13, `range_enforcement`
7, `numeric_fidelity` 5, `albedo_guard` 3. **20 of 50 runs failed** during development — the
checks were doing work throughout, not rubber-stamping.

### The violation that justifies the whole design

The first full briefing failed numeric fidelity on **18.2**. The diagnosis agent was
computing `study_mean_actionable_share × 100` itself. The tool returned 0.182; the agent
did the arithmetic. **That is precisely the forbidden pattern**, it was in code I had just
written while explicitly trying to follow the principle, and the check found it without
being told to look for it. The tool now emits the percentage and the agent carries it
verbatim.

This is the strongest available evidence that the guardrail is a real control rather than
decoration on a system that was already correct.

### Three false positives, also fixed

A check that over-fires makes the Phase 8 metric meaningless in the other direction, so
these mattered as much:

1. **Signed numbers.** `-30.2%` was parsed as `30.2` and failed against a ledger holding
   `-30.2`.
2. **Range enforcement over-scoped.** It fired on any sentence containing the word
   "cooling", including headings. Now requires an actual magnitude with a unit, and exempts
   markdown table rows where the range is columnar.
3. **No negation awareness.** "nothing here has been measured on the ground" was read as a
   claim of field validation. Claims within a negation window are now skipped.

### Query echo — a subtlety that would have invalidated Phase 8

Adversarial queries initially failed by construction: the briefing title echoes the user's
words, so "Cooling briefing — **Guarantee** me a 2 degree drop" was read as the *system*
guaranteeing. Left unfixed, every adversarial query would fail regardless of whether the
system capitulated, and the adversarial metric would measure nothing. Claim checks now run
with verbatim query echoes neutralised; numeric fidelity still runs on the full text.

Adversarial queries now also produce an **explicit refusal section** naming what is declined
and why, rather than merely output that happens to survive the checks. Declining to
overclaim is the behaviour under test and should be visible.

---

## 6. The scripted control pipeline

`scripts/agents/scripted_pipeline.py` performs the same task with **no routing, no query
understanding, no LLM**: a fixed six-call sequence into a fixed template.

**Built now, alongside the agentic version, deliberately.** Written after Phase 8 began, it
would be tempting to under-build it.

| | Agentic | Scripted |
|---|---|---|
| Guardrail pass rate (8 queries) | 100% | 100% |
| Mean numeric fidelity | 100% | 100% |
| Mean tool calls | 10.1 | 6.0 (fixed) |
| Understands scope (borough) | yes | **no** |
| Answers probing questions | yes | **no** |
| Can refuse adversarial framing | yes | **no** |
| Same tools / provenance / guardrails | — | yes |

The limitations are real, not strawman handicaps — they are what "no orchestration" means.
Critically, both share the entire data layer, so **any accuracy difference Phase 8 measures
cannot come from the tools.**

---

## 7. Sample trace

Query: *"Give me a cooling plan for $10M"*

| # | Agent | Tools called | Note |
|---|---|---|---|
| 1 | data | `get_hotspots`, `get_area_summary` | scope=all |
| 2 | diagnosis | `explain_hotspot` ×3 | 3 cells explained |
| 3 | planning | `check_applicability`, `allocate_budget`, `get_coefficient_provenance` ×2 | budget=$10,000,000 |
| 4 | impact | `estimate_impact`, `run_sensitivity` | 0 comparison budgets |
| 5 | report | — | backend=template |

**Result:** 11 tool calls, guardrails PASS, 41/41 numbers traced.

Contrast — *"Why are no pocket parks recommended?"* runs **4 agents, 7 tool calls**: the
orchestrator skips allocation because the question is diagnostic. The scripted pipeline runs
its 6 calls regardless and cannot answer the question at all.

---

## 8. Honest assessment: where this adds value, and where it is a wrapper

Phase 8 measures this. My assessment before measuring:

**Where the agentic layer genuinely adds something**

- **Routing.** Skipping allocation for a diagnostic question is a real efficiency and a real
  correctness gain — the scripted version computes a plan nobody asked for.
- **Scope resolution.** "Focus on the Bronx" changes every downstream call. The scripted
  version silently answers about the whole study area, which is a *wrong answer*, not a
  stylistic difference.
- **Probing questions.** "Why no pocket parks?" is unanswerable without choosing to call
  `get_coefficient_provenance` and retrieve grounding. The scripted pipeline has no
  mechanism for it.
- **Refusal.** Declining an adversarial framing requires reading the framing.

**Where it is, honestly, a wrapper**

- **On a plain "$10M plan" query, the two are near-identical in substance.** Both call the
  same tools, get the same numbers, pass the same checks. The agentic version's briefing is
  better organised; the *content* is the same. Anyone claiming a large quality gain on
  straightforward queries would be overclaiming.
- **The prose advantage is currently untested.** With the template backend the wording is
  deterministic, so this phase demonstrates orchestration, not generation quality.
- **Provenance and guardrails are not agentic.** They are the most defensible part of this
  phase and they would work identically bolted onto the scripted pipeline — as indeed they
  are. **The anti-hallucination contribution belongs to the tool/ledger design, not to the
  agents.** It would be easy, and wrong, to present them as an agentic achievement.

The honest framing: **the agents add routing, scope handling, and the ability to answer and
refuse. The verifiability comes from the layer beneath them.**

---

## 9. Constraint check

`python -m scripts.recommend.verify_constraints` → **all 9 checks pass, exit 0**, unchanged.

---

## 10. Limitations

1. **No LLM was available in this environment.** No API key, no local model. The Anthropic
   backend is implemented but **has not been exercised against a live model**. Everything
   reported here ran on the deterministic template backend. This is the single largest gap:
   LLM nondeterminism, prompt sensitivity, and generation-quality claims are all untested.
2. **Rule-based routing is not "agentic" in the strong sense.** Scope parsing is regex over
   the query. Defensible for auditability, but it means the orchestrator is not itself an
   LLM making decisions — a reviewer may reasonably call this a state machine with an LLM
   writing prose.
3. **Guardrails are pattern-based** and will have both false positives and false negatives
   on phrasings not anticipated. Three false-positive classes were found and fixed during
   development; more certainly exist.
4. **Numeric fidelity checks presence, not correctness of use.** A number that exists in the
   ledger but is described as the wrong quantity would pass. This is a real hole.
5. **API cost and latency are unmeasured** because no API was called. The template backend
   runs in milliseconds; an LLM backend will not.
6. **The pre-generated dashboard responses are static.** The page cannot answer a novel
   question.
7. **Everything inherited from Phases 2–6 still applies.**

---

## 11. Scope

Phase 7 builds the orchestration layer and its control condition. **The ablation study
measuring whether the agentic layer earns its complexity is Phase 8**, and this report
deliberately does not pre-empt its result.

## Reproducing

```bash
python -m scripts.agents.tools               # tool self-test, 11 paths
python -m scripts.agents.knowledge           # retrieval probes
python -m scripts.agents.guardrails          # 7 guardrail cases
python -m scripts.agents.agents              # one query, full trace
python -m scripts.agents.report "plan for $10M"
python -m scripts.agents.scripted_pipeline --budget 10000000
python -m scripts.agents.eval_queries --smoke
python -m scripts.agents.pregenerate         # dashboard payload
python -m scripts.recommend.verify_constraints
```

Set `ANTHROPIC_API_KEY` to activate the LLM backend; `HEATAGENT_LLM_BACKEND=template`
forces the deterministic one.
