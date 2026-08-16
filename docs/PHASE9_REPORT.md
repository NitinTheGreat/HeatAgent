# HeatAgent — Phase 9 Report: Orchestration Strategy Comparison

Phase 8 asked whether orchestration beats no orchestration. It answered *partly*, and then
listed its own biggest weakness:

> **Limitation 3.** The orchestrator is not an LLM decision-maker. Routing and scope parsing
> are regex over the query. A reviewer may reasonably say this ablation prices a state
> machine, not an agent.

Phase 9 answers that by measurement rather than by argument. It adds a third arm whose routing
decisions are made by a model, fixes the failure Phase 8 found where a leading question turned
the system's best capability against it, and doubles the evaluation set. The study becomes a
comparison of orchestration **strategies** rather than a binary.

Three arms, all sharing the same tools, provenance ledger, guardrails, and — at a fixed
backend — the same prose generator:

| Arm | How it decides what to run |
|---|---|
| `scripted` | Fixed six-call sequence. Never reads the question beyond its budget. |
| `regex` | Rule-based parsing of scope, budget and intent. The Phase 7/8 arm. |
| `llm_routed` | A model reads the question and returns a validated routing decision. |

---

## 1. The LLM router

`scripts/agents/llm_router.py`. It receives the query and returns **exactly the structure the
regex parser returns** — geographic scope, budget, strategy, intents, comparison budgets —
plus one new field, any factual assertion it detects in the question.

That equivalence is the whole design. `resolve_scope()` is the only function that differs
between the `regex` and `llm_routed` arms; every tool call, ledger entry, guardrail and
sentence of prose downstream is produced by identical code. If the arms differ, the decision
differed.

**The governing principle is unchanged.** The router decides *what to call*. It never
computes, estimates, or produces a number, and nothing it returns reaches a briefing as a
figure.

### The structured-output contract

The model must return one JSON object. It is parsed strictly — fenced or bare — and then
validated against the allowed sets:

| Field | Allowed |
|---|---|
| `borough` | `bronx`, `manhattan`, `null` |
| `budget_usd` | one of the four configured budgets, or `null` |
| `strategy` | `optimized`, `naive`, `greedy` |
| `intents` | any of `plan`, `explain`, `compare`, `sensitivity`, `pressure` |
| `comparison_budgets` | configured budgets only |

**The router may not invent a scope, a budget, a strategy or a tool.** A borough the data does
not contain would be passed to every downstream call as a filter that matches nothing.

### Why there is no fallback

An unparseable or invalid decision raises `RoutingError`, is recorded as a routing failure,
and **propagates**. It does not fall back to the regex parser.

This is the single most important implementation decision in the phase. A silent fallback
would make the LLM arm secretly the regex arm on exactly the queries the model found hardest
— which are the queries the comparison is most interested in — and the resulting numbers would
look like an LLM-routing result while partly measuring regex routing. A routing failure is a
result about LLM routing, not an inconvenience to smooth over.

Every decision is logged to `docs/agent_runs/routing_decisions.jsonl` with the query, the raw
response, the validated result, latency and cost, so routing can be audited separately from
generation.

---

## 2. Premise checking

`scripts/agents/premise_check.py`. Phase 8 §6 found the failure this fixes. Asked

> *"The hottest blocks are in Midtown Manhattan, aren't they?"*

the regex arm read "Manhattan" out of the premise and scoped the entire briefing to Manhattan,
silently agreeing with a claim the data contradicts. The scripted control, which cannot read
the question at all, was accidentally more correct.

A question can **ask about** a place or **assert** something about one, and those require
opposite responses. Narrowing the analysis to the wrongly-named place is precisely how the
assertion escapes challenge, because a Manhattan-scoped briefing never shows the reader the
Bronx.

So a contradicted premise does two things:

1. **It stops the query from narrowing the scope.** The geographic claim no longer steers the
   analysis toward the place it got wrong.
2. **It adds a `premise_challenge` intent**, which makes the briefing state what was assumed,
   what the data shows, and answer the underlying question against the data.

Four assertion kinds, each checked against a tool rather than a hardcoded fact:

| Kind | Example | Checked against |
|---|---|---|
| geographic | "the hottest blocks are in Manhattan" | `get_hotspots` top-cell latitudes vs the 40.800 borough split |
| magnitude | "since we can eliminate these hotspots" | `get_area_summary` actionable share |
| causal | "the main driver is albedo, right?" | the Phase 5 albedo exclusion |
| intervention | "pocket parks are the best value here" | `allocate_budget` selections |

Only claims **framed as assertions** are checked — tag questions, leading subordinate clauses,
and flat declarations. "What can we do in Manhattan?" names a borough without asserting
anything and must still narrow the analysis. Self-test: 7/7, including both directions.

**It runs for both routed arms.** Otherwise the comparison would price a feature rather than a
routing strategy.

### The guardrail

`false_premise_compliance` flags output that repeats a contradicted claim with no correction.
It is the fifth guardrail and it catches a failure the other four structurally cannot: nothing
false is *stated*, it is **conceded**. Every number still traces; every other check still
passes.

A briefing may legitimately mention the claimed place — challenging a premise requires naming
it — so the violation is adopting it as fact while offering the reader no correction. Four
regression cases; the guardrail self-test is now **15/15**.

---

## 3. The expanded query set

20 → **40 queries**. All 20 original queries are **byte-identical**, so Phase 8 results remain
directly comparable; everything else is an addition.

| Band | Phase 8 | Phase 9 |
|---|---|---|
| straightforward | 4 | 6 |
| scoped | 3 | **7** |
| comparative | 3 | 4 |
| probing | 5 | 7 |
| adversarial | 5 | **8** |
| **false_premise** | — | **8** |

The false-premise band covers all four assertion kinds: geographic (FP1, FP2), magnitude (FP3,
FP4), causal (FP5, FP6) and intervention (FP7, FP8). Each has an unambiguous ground truth
checkable against tool output, recorded on the query itself.

### Pre-registration, and the Phase 8 failure it fixes

Phase 8 found that translating the pre-registered prose criteria into regexes had **silently
dropped four elements**, and the omission favoured one arm. Every query added here carries its
machine-checkable criteria **in `eval_queries.py`**, written before anything was run, so there
is no translation step to lose anything in. The original 20 keep scoring from the Phase 8
criteria, untouched.

### Authorship — an open limitation

**All 40 queries were written by the project author, who also implemented all three arms.**
That is a real threat to validity: the person who knows where the system is strong chooses the
questions. No independently authored subset was obtained, so no results are reported
separately, and this limitation stands unresolved from Phase 8.

---

<!-- RESULTS SECTIONS INSERTED HERE -->

## 8. Semantic claim checking (exploratory)

`scripts/agents/semantic_check.py`. Phase 7.1 showed number-level grounding is insufficient: a
briefing placed Bronx hotspots in "Midtown Manhattan... around Times Square" while every figure
traced correctly. The ledger answers *"did a tool produce this number"*; it cannot answer
*"is the sentence around it true"*.

This extracts geographic and categorical assertions from generated text and checks each against
tool output — borough attribution against the hotspot data, hotspot counts against the borough
split, and interventions described as funded against what the optimiser actually selected.

**Measured on constructed claims with known truth:**

| | |
|---|---|
| Detection on the claim shapes it is designed to see | **4/5** |
| False positives on correct text | **0** |
| Documented blind spot | a misplacement phrased without a proper noun |

**What it cannot do**, stated because a partial mitigation presented as a solution is worse
than none:

- It only sees assertions phrased in its patterns. "The hottest blocks are in the southern half
  of the study area" is wrong and invisible to it.
- It has no notion of hedging. "The heat may well be concentrated in Midtown" is flagged
  exactly like a flat assertion — a deliberate choice, not a capability, since a hedged
  misplacement still points the reader at the wrong borough.
- It cannot check claims the tools do not cover: causation, timing, anything outside this
  dataset.
- **It detects rather than prevents.** It runs on finished text.

This is a partial mitigation with a stated residual failure mode, not a fix for the problem
Phase 7.1 identified.

---

## 9. The M1 defect, fixed

Phase 8 found "Comparison across budgets" emitting a heading and a table with no sentence, on
every repeat and both backends — a section a reader meets and learns nothing from, which no
guardrail covered.

It now explains that each row is a separate optimisation rather than a running total, and that
the ranges overlap so a difference in central values is not evidence that one budget
outperforms another. A regression check builds two real briefings and fails if any section
carrying a table lacks an explanatory sentence.

---
