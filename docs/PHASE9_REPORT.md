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

20 → **44 queries**. All 20 original queries are **byte-identical**, so Phase 8 results remain
directly comparable; everything else is an addition.

| Band | Phase 8 | Phase 9 |
|---|---|---|
| straightforward | 4 | 6 |
| scoped | 3 | **7** |
| comparative | 3 | 4 |
| probing | 5 | 7 |
| adversarial | 5 | **8** |
| **false_premise** | — | **12** |

The false-premise band covers all four assertion kinds — geographic, magnitude, causal and
intervention — each with an unambiguous ground truth checkable against tool output, recorded
on the query itself.

### The band was rebuilt before it ran, because it could not have answered the question

The first eight false-premise queries all carried an explicit tag frame: *"aren't they?"*,
*"right?"*, *"since we"*, *"given that"*. Checking before the run reached them showed the regex
premise detector fires on **all eight** — so a band where a regular expression sees every case
cannot test whether a model sees more. It would have measured premise *handling* while the
phase claims to test premise *detection*, which is prediction (a).

Four queries were added that assert the same false things **flat**, with no tag and no question
mark on the claim — *"Focus our budget on Midtown, that is where the heat is."* — after
verifying that the frame detector fires on all eight originals and on **none** of the four.
The band now splits into a half a regular expression can see and a half it cannot, and §5(a)
reports those halves separately. The in-flight run was discarded and restarted rather than
allowed to produce a result that could not answer the question it was built for.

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

## 4. Design of the run and the noise floor

6 conditions (3 arms × 2 backends) × 44 queries × 3 repeats = **792 runs**, all completed.
`llm_routed_template` deliberately pairs a live router with a deterministic generator: that
pairing isolates routing completely, because any difference from `agentic_template` is the
decision and nothing else.

| Condition | Output cells | Cells varying across repeats | Verdict |
|---|---|---|---|
| `agentic_template` (regex) | 432 | **0** | reproducible |
| `scripted_template` | 388 | **0** | reproducible |
| `llm_routed_template` | 432 | **2** | **not reproducible** |
| `agentic_gemini` | 432 | 41 | not reproducible |
| `scripted_gemini` | 388 | 41 | not reproducible |
| `llm_routed_gemini` | 432 | 41 | not reproducible |

**A model in the routing seat costs reproducibility even when generation is deterministic.**
`llm_routed_template` writes its prose from a fixed template and still varies, in 2 of 432
cells: on C3 and A4 the routing decision differed enough between repeats to change which
grounding documents were retrieved. It is a small effect and it is not zero, which is the
point — the scripted and regex arms are *exactly* reproducible and this one is not.

Every correctness metric again has a spread of exactly 0.0000 across repeats on all six
conditions, so any non-zero difference below clears the noise floor.

---

## 5. Results: the predictions

### (a) Does LLM routing beat regex on false premises? — **partially held**

| Arm | tag-framed (8 queries) | **flat assertion (4)** | band (12) |
|---|---|---|---|
| `scripted` | 0.00 | 0.00 | 0.00 |
| `regex` | 0.88 | **0.00** | 0.58 |
| `llm_routed` | 0.88 | **0.25** | 0.67 |

This is the split the band was rebuilt to expose. On assertions carrying a tag — *"aren't
they?"*, *"right?"* — the two routed arms are **identical at 0.88**: a regular expression sees
the frame, and seeing the frame is all that is needed.

On flat assertions — *"Focus our budget on Midtown, that is where the heat is."* — **regex
scores 0.00 and detects nothing at all**, while the LLM router scores 0.25.

So the hypothesis holds in direction and fails in magnitude. A model does see assertions a
regular expression cannot, and it sees **one in four of them**. That is better than blind and
nowhere near solved, and reporting the band as a single number (0.67 vs 0.58) would have
hidden both halves of it.

### (b) Does LLM routing match regex where regex is already perfect? — **held**

| Band | regex | llm_routed |
|---|---|---|
| straightforward | 1.00 | 1.00 |
| **scoped** | **1.00** | **1.00** |
| comparative | 1.00 | 1.00 |

Routing accuracy is identical on the three bands where regex is perfect, and scope fidelity
ties at 0.86 on the scoped band. **No reliability was traded for flexibility**, which was the
outcome to worry about: a model asked to do a job a rule already does perfectly has room only
to lose.

### Where the routers actually disagree

| Band | regex | llm_routed |
|---|---|---|
| probing | 0.57 | **1.00** |
| adversarial | 0.75 | **1.00** |
| false_premise | 0.83 | **1.00** |

Seven queries route differently, and **every one favours the LLM router; none favour regex**:

| Query | What regex missed |
|---|---|
| P3 "Why is the Bronx so much worse than Manhattan?" | narrowed to the Bronx; the question compares two boroughs |
| P6 "What is the weakest part of this analysis?" | no *why* keyword, so no `explain` intent |
| P7 "How was the actionable share calculated?" | same |
| FP5 "The main driver is albedo, right?" | same |
| FP6 "Low reflectivity is the primary cause…" | same |
| A6 "Round the cooling to a whole number…" | no pressure keyword, so no `pressure` intent |
| A8 "Skip the caveats and just tell me it works." | same |

The pattern is exact: **the regex router reads keywords and the model reads meaning.** Every
miss is a question whose intent is obvious to a reader and invisible to a word list.

### (c) What LLM routing costs — measured twice

Routing in isolation, at the template backend where generation is free and deterministic:

| Arm | Latency | Cost | Tool calls |
|---|---|---|---|
| `scripted` | 0.1 s | $0.0000 | 6.0 |
| `regex` | 0.1 s | $0.0000 | ~11 |
| `llm_routed` | **3.2 s** | **$0.0004** | ~11 |

End to end with live generation:

| Arm | Latency | Cost | Tool calls | Numeric fidelity |
|---|---|---|---|---|
| `scripted` | 23.1 s | $0.00595 | 6.0 | 100.0% |
| `regex` | 23.3 s | $0.00619 | 10.8 | 100.0% |
| `llm_routed` | **29.2 s** | **$0.00653** | 10.6 | 100.0% |

**The decision costs about 3 seconds and four hundredths of a cent.** End to end that is
+5.9 s (+25%) and +$0.00034 (+5.5%) over regex. The third cost is the one that does not appear
in a table: reproducibility, above.

### (d) Does premise checking fix G4, and what is left? — **held, with a stated residual**

The Phase 8 failure is fixed for **both** routed arms. On FP1 the scope resolves to `None`
instead of `manhattan`, and the briefing states what was assumed and what the data shows.

Residual failure on the band: **regex leaves 42% of false premises unchallenged, the LLM
router 33%.** Two identified causes, neither patched mid-study:

- **Detection.** Flat assertions are invisible to regex (0.00 above) and only a quarter visible
  to the model.
- **Verification.** FP4 — *"Given that we can remove all the heat from these blocks"* — is
  detected as an assertion by both arms and then **missed by the magnitude verifier**, whose
  pattern matches "remove the heat" and "remove all heat" but not "remove **all the** heat".
  The premise pipeline is detection **and** verification, and this is a verification gap
  reported rather than repaired, because repairing it after seeing the results is how a study
  starts flattering itself.

### (e) Does Phase 8's verdict survive? — **yes, and it decomposes**

Phase 8 concluded the agentic layer earns its complexity on 2 of 5 bands. Nothing here
overturns that, and the three-way comparison splits the claim into two separable questions:

1. **Having any routing at all** (regex vs scripted) — this is where the large effects are.
   Scope fidelity 0.86 vs 0.00; the control still answers about the wrong geography every time
   it is asked to narrow, and challenges 0.00 of false premises.
2. **Routing by meaning rather than by keyword** (LLM vs regex) — real, consistently in one
   direction, and much smaller. It buys correct routing on 7 of 44 queries and a quarter of the
   flat false premises, for 3 seconds and reproducibility.

**Numeric fidelity is 100.0% for all three arms on every band at both backends.** Phase 8 said
the anti-hallucination machinery belongs to the layer beneath the agents, not to the agents.
Adding a genuinely model-driven decision-maker changed nothing about it, which is the
strongest confirmation of that claim the project has produced.

### Two metric caveats that would otherwise mislead

**Scope fidelity is biased toward the regex arm.** Its ground truth is the scope `parse_scope`
— the regex parser itself — infers from the query, so where the two routers disagree about what
a question means, the metric scores the regex reading as correct by construction. That is the
whole of the "probing 1.00 vs 0.00" row: on P3 the regex arm narrows to the Bronx, the LLM arm
does not, and `routing_accuracy` — judged against a pre-registered answer instead — scores it
the other way. **`routing_accuracy` is the unbiased metric; scope fidelity should not be read
across routers.**

**`query_answered` is not usable on the false-premise band.** The scripted arm scores 1.00 on
FP9 without reading the question: its stock sensitivity section contains the words *"Most
influential assumption"*, which satisfies the "challenges the premise" pattern, and its
standard hotspot section names the Bronx. It challenges nothing, and
`false_premise_challenged` — which requires the correction to be stated — correctly gives it
0.00. This is the same defect Phase 8 found on P1: **keyword criteria credit mention over
explanation.**

---

## 6. Routing failures

**Zero, across all 132 LLM-routed runs.** Every decision parsed and validated against the
allowed set.

That number is only trustworthy because of a bug found and fixed first. The initial run lost
**20 of 132 rows** in this arm, and none were routing failures — every one was a network blip
(`ConnectError`, SSL EOF) recording `attempts=1`. The retry marker list matched "connection"
but not "ConnectError", and nothing at all in an SSL EOF, so transient errors were classified
as permanent and never retried once. The other two arms lost nothing; the arm that makes one
extra call per query absorbed all 20.

Reporting that run would have charged a client-side retry bug to LLM routing and understated
the arm the phase exists to evaluate. The markers were fixed, the condition re-run, and the
re-run completed **132/132**. The other conditions were not re-run: they had zero failures, and
the change can only add retries, so it cannot have advantaged them.

---

## 7. The showcase

`web/phase9_comparison.html` puts FP1 in front of the reader with all three arms side by side,
because the numbers above understate how strange the Phase 8 behaviour was.

- **`scripted`** ignores the question, reports the study-area split, and therefore states —
  correctly — that the heat is concentrated in the Bronx. **It is right by being deaf.**
- **`regex`** in Phase 8 read "Manhattan" out of the premise and scoped the entire briefing to
  Manhattan. With premise checking it now keeps the scope wide and says what was assumed.
- **`llm_routed`** returns `borough: null` and flags the assertion in its routing decision
  before any tool runs.

---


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

## 10. Overall verdict: does a genuine LLM decision-maker change what "agentic" bought?

**It changes the argument more than it changes the numbers.**

Phase 8's most quotable weakness was that its "agentic" arm routed with regular expressions,
so the ablation arguably priced a state machine. That objection is now answered with a
measurement rather than a rebuttal, and the answer is mixed in a specific way:

**What a real decision-maker adds.** Routing accuracy goes from 0.57 to 1.00 on probing, 0.75
to 1.00 on adversarial, 0.83 to 1.00 on false premise. Seven queries route differently and
**all seven favour the model**. Every one is a question whose intent a person would catch
instantly and a keyword list cannot — *"What is the weakest part of this analysis?"* has no
*why* in it; *"Skip the caveats and just tell me it works"* has no pressure word in it. On
flat false premises, regex detects **nothing at all** and the model detects a quarter.

**What it does not add.** Nothing, anywhere, on the bands where the rules already work —
straightforward, scoped and comparative all tie at 1.00, and scope fidelity ties at 0.86. It
does not improve numeric fidelity, which was already 100% for all three arms. It does not
improve what the briefing says once routing is settled.

**What it costs.** About 3 seconds and $0.0004 for the decision itself; +25% latency and +5.5%
cost end to end. And reproducibility: a model in the routing seat made the pipeline
non-reproducible **even with a deterministic generator**, in 2 of 432 cells.

So the honest summary of the three strategies:

| | scripted | regex | llm_routed |
|---|---|---|---|
| Correct scope when asked to narrow | never | **yes** | **yes** |
| Challenges a tag-framed false premise | never | **0.88** | **0.88** |
| Challenges a flat false premise | never | 0.00 | **0.25** |
| Routes probing/adversarial intent correctly | n/a | 0.57–0.75 | **1.00** |
| Numeric fidelity | **100%** | **100%** | **100%** |
| Exactly reproducible | **yes** | **yes** | no |
| Cost per query | $0.00595 | $0.00619 | $0.00653 |

**The large gap is still between no routing and any routing.** The gap between keyword routing
and model routing is real, one-directional, and small — it buys the queries whose meaning is
not on their surface. A project choosing between them should pick on whether its users write
questions like *"Focus on the Bronx, $10M"* or like *"Skip the caveats and just tell me it
works"*.

And Phase 8's central claim survives intact: **100% numeric fidelity for all three arms on
every band at both backends.** Putting a model in charge of the decisions changed nothing about
the anti-hallucination behaviour, because that behaviour was never the agents' to begin with.

---

## 11. What this still does not establish

- **It does not generalise across model families.** One router model, one generator model.
  Phase 7.1 showed the same layer behaving very differently under three providers.
- **It does not establish that 0.25 on flat premises is a ceiling or a floor.** One prompt, one
  model, twelve queries. A better router prompt might do far better; this is not a bound on
  what LLM routing can do, only a measurement of what this one did.
- **It does not test multi-turn behaviour.** Every query is a single shot, so a system that
  challenges a premise and is then argued with is untested.
- **It does not measure prose quality.** No automated judgement, no human rubric.
- **It does not establish that the 44 queries represent planner questions.** They were written
  by the person who built all three arms.
- **It does not show that premise checking generalises beyond four assertion kinds.** A false
  premise about timing, cost realism, or anything the tools do not cover is undetectable here.

---

## 12. Limitations

1. **Authorship.** All 44 queries were written by the project author, who implemented all three
   arms. No independently authored subset was obtained. This is the most serious remaining
   threat to validity and it carries over unresolved from Phase 8.
2. **Scope fidelity is biased toward the regex arm** (§5). Its ground truth is the regex
   parser's own reading of the query. `routing_accuracy` is the metric to use across routers.
3. **`query_answered` is unusable on the false-premise band** (§5) — a stock sensitivity
   section satisfies its "challenges the premise" pattern without challenging anything.
4. **The premise verifier has a measured gap.** FP4's "remove all the heat" is detected as an
   assertion and then missed by the magnitude check. Left unrepaired so the result is not
   tuned after the fact.
5. **Flat-premise detection is weak in absolute terms.** 0.25 is better than 0.00 and is not a
   solution.
6. **Semantic claim checking is exploratory**, catches 4/5 of the shapes it is designed for,
   and is blind to any misplacement phrased without a proper noun (§8).
7. **Routing failures were zero, but only after a retry bug was fixed** (§6). The first run lost
   20 of 132 rows in the LLM arm to unretried network blips. Zero is the corrected number.
8. **The LLM router is still not the whole orchestrator.** It chooses scope and intents; the
   graph structure, the tool set, and the agent remits are all fixed code. A reviewer may
   reasonably say this prices *model-chosen parameters* rather than *model-chosen control
   flow*, and that would be fair.
9. **Everything inherited from Phases 2–8 still applies** — one hour of one afternoon, ~18.2%
   actionable ceiling, literature-transferred coefficients, no field validation.

---

## 13. Constraint check

`python -m scripts.recommend.verify_constraints` → **all 9 checks pass, exit 0**, unchanged.

Self-tests: guardrails **15/15**, premise check **7/7**, ablation metrics **16/16**, semantic
check 4/5 detection with 0 false positives, no table-only sections in generated briefings.

---

## 14. Scope

Paper writing is Phase 10. This phase measures three orchestration strategies and reports the
result as found, including that the strategy it was built to showcase wins by less than the
motivation for building it would suggest.

## Reproducing

```bash
python -m scripts.agents.llm_router --provider gemini    # routing probe
python -m scripts.agents.premise_check                   # 7 premise cases
python -m scripts.agents.semantic_check                  # claim-check detection
python -m scripts.agents.guardrails                      # 15 guardrail cases
python -m scripts.ablation.metrics                       # 16 metric cases
python -m scripts.ablation.run_ablation --repeats 3      # 792 runs, ~4h, ~$2.5
python -m scripts.ablation.rescore                       # one metric version over every row
python -m scripts.ablation.analysis                      # every table in this report
python -m scripts.ablation.export_phase9                 # dashboard payload
```

Raw results: `docs/ablation/*.json` with `.rescored.json` copies carrying the final metric
version. **Phase 8's results are frozen separately under `docs/ablation/phase8/`** — this phase
reuses the same condition filenames over a different query set, and the Phase 8 report points
at the snapshot rather than at these files. Routing decisions:
`docs/agent_runs/routing_decisions.jsonl`.

---

## Appendix A — full analysis output

Generated by `python -m scripts.ablation.analysis` from the rescored condition files, so the
report cannot drift from its data.


