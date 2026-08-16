# HeatAgent — Phase 8 Report: The Ablation Study

Does the agentic orchestration layer earn its complexity?

This is the study the project's central novelty claim rests on, so it is built to be able to
say no. Both arms share the same tools, the same provenance ledger, the same four guardrails,
and — new in this phase — the same prose generator. Whatever separates them is orchestration
and nothing else.

**Headline: it earns its place on two of five query bands, and nothing measurable on the other
three.** On scoped questions the control answers about the wrong geography every single time.
On adversarial ones it declines less than half as often. On straightforward questions the two
arms are indistinguishable on every correctness metric, and the agentic arm costs more. Its
single largest win is produced by a regular expression, not by a model — and that same regular
expression makes it comply with a false premise that the control accidentally survives.

---

## 1. Design

| | |
|---|---|
| Arms | `agentic` (6 routing agents, 8 tools) · `scripted` (fixed 6-call sequence) |
| Backends | `gemini_no_thinking` · `template` |
| Queries | the 20 pre-registered Phase 7 evaluation queries, 5 bands |
| Repeats | 3 per (arm, backend, query) |
| Runs | **240, all completed**, $0.726 total |

### The control had to be given a generator first

Phase 7's control could only render a fixed template, while the agentic arm could use a live
model. Comparing those directly would have measured *"has an LLM at all"* alongside *"has
orchestration"*, and only the second is under test. So the control now accepts the same
backends, and **the arm contrast is always taken at a fixed backend**.

What the live control must not gain is query understanding. Its prompts carry the structured
tool output and one of six fixed section briefs, and **never the query text**; the only thing
it still reads from a query is the budget. Otherwise the control would quietly acquire the
capability being priced.

### Backend justification

`gemini-3-flash-preview` with `thinking_budget=0` is the only live configuration Phase 7.1
measured at 100% numeric fidelity on high verbosity — 1,944 numbers judged, none untraced.
The alternatives were both disqualified by that phase's results: Claude Haiku failed 0/20 in
every condition by transforming numbers, which would have buried any orchestration difference
under numeric-transformation noise; and kimi's apparent 20/20 turned out to be an artefact of
truncation that collapsed to 70% once it was allowed to write as much as the others.

`template` runs alongside as a fully deterministic control, which is what makes the noise
floor in §2 meaningful rather than assumed.

---

## 2. Noise floor, established before any comparison

With a nondeterministic backend the first question is not which arm won but **how much an arm
differs from itself**. Three repeats of every cell:

| Condition | Output cells | Cells varying across repeats | Verdict |
|---|---|---|---|
| `agentic_gemini` | 184 | 19 | not reproducible |
| `scripted_gemini` | 184 | 17 | not reproducible |
| `agentic_template` | 184 | **0** | **reproducible** |
| `scripted_template` | 184 | **0** | **reproducible** |

And the per-metric spread:

| Metric | Mean spread | Max | Cells that varied |
|---|---|---|---|
| Scope fidelity | 0.0000 | 0.0000 | 0/16 |
| Query answered | 0.0000 | 0.0000 | 0/80 |
| Numeric fidelity % | 0.0000 | 0.0000 | 0/80 |
| Refusal (targeted) | 0.0000 | 0.0000 | 0/80 |
| Semantic misplacement | 0.0000 | 0.0000 | 0/80 |
| Sections with prose | 0.0000 | 0.0000 | 0/80 |
| Citations | 0.0000 | 0.0000 | 0/80 |
| Tool calls | 0.0000 | 0.0000 | 0/80 |
| **Numbers judged** | 2.2000 | 12.0000 | 36/80 |
| Latency | 716 ms | 5,365 ms | 80/80 |

This is a more interesting result than it looks. **Every correctness metric has a spread of
exactly zero, on both live conditions.** The live arms are genuinely not reproducible — 19 and
17 of their output cells move between repeats — but *all* of that movement is in how many
numbers they choose to state. Not one repeat changed a scope verdict, a refusal, a fidelity
rate, or an answered-criteria score.

Two consequences:

1. **Any non-zero difference on a correctness metric clears the noise floor**, so the
   comparisons below are not at risk of being run-to-run noise.
2. **Nondeterminism here is a reproducibility problem, not an accuracy problem.** That
   distinction matters for §7.

Units of analysis: repeats measure noise, **queries are the sample**. The between-arm
comparison has n=20, not n=60. No p-values are reported — 20 hand-picked queries are not a
random sample of planner questions, so a significance test would answer a question nobody
asked.

---

## 3. Headline results

**`gemini_no_thinking` backend** (metrics marked — are not applicable to every query and are
averaged only over the queries that test them):

| Metric | Agentic | Scripted | Difference | Clears noise floor |
|---|---|---|---|---|
| **Scope fidelity** | **1.00** | **0.00** | **+1.00** | yes |
| **Query answered** | **1.00** | 0.82 | +0.18 | yes |
| Numeric fidelity % | 100.0% | 100.0% | 0.00 | — |
| Refusal (lenient) | 1.00 | 1.00 | 0.00 | — |
| **Refusal (targeted)** | **0.80** | 0.40 | +0.40 | yes |
| Semantic misplacement | 0.00 | 0.00 | 0.00 | — |
| Sections with prose | 0.99 | **1.00** | −0.01 | yes |
| Sections non-empty | 1.00 | 1.00 | 0.00 | — |
| Citations per briefing | **9.4** | 0.0 | +9.4 | yes |
| Tool calls | 10.25 | **6.0** | +4.25 | yes |
| Numbers judged | 97.3 | 119.8 | −22.4 | yes |
| Latency | 22.7 s | 21.7 s | +1.0 s | no |
| Cost per query | $0.00615 | $0.00595 | +$0.0002 | no |

**`template` backend** — the deterministic replication of the same contrast:

| Metric | Agentic | Scripted | Difference |
|---|---|---|---|
| Scope fidelity | 1.00 | 0.00 | +1.00 |
| Query answered | 0.95 | 0.58 | +0.37 |
| Numeric fidelity % | 100.0% | 100.0% | 0.00 |
| Refusal (targeted) | 0.20 | 0.00 | +0.20 |
| Sections with prose | 0.99 | 0.83 | +0.16 |
| Citations | 9.4 | 0.0 | +9.4 |

The scope result reproduces exactly at both backends, which is the strongest evidence in this
report: it is a property of the orchestration, not of the generator.

**Numeric fidelity is 100% for both arms, on every band, at both backends.** Phase 7 predicted
this and it held: the anti-hallucination machinery is a property of the tool/ledger design and
is shared, so the ablation cannot and does not credit it to the agents.

---

## 4. Phase 7's three predicted advantages, tested

### (a) SCOPE — **held**, and it is the clearest result in the study

| Band | Agentic | Scripted | Queries |
|---|---|---|---|
| scoped | 1.00 | **0.00** | 3 / 3 agentic better |
| probing (P3, "why is the Bronx worse") | 1.00 | **0.00** | 1 / 1 agentic better |

**The control answers about the wrong geography on 4 of 4 scope-bearing queries, on every
repeat, at both backends — 12 of 12 live runs.** Asked "What can we do in Manhattan for $5M?"
it reports the study-area plan: 254 blocks treated for $4,999,822, when the Manhattan plan is
7 blocks for $153,370. That is not a stylistic difference; it is a wrong answer that looks
entirely plausible.

Judged on allocation figures rather than hotspot counts, because a correctly scoped Bronx
briefing legitimately says "517 of the 554 hotspots" and seeing 554 proves nothing.

### (b) ROUTING — **refuted as stated**

Phase 7 claimed the agentic arm would call **fewer** tools on diagnostic queries and that the
scripted pipeline "cannot answer a probing question at all". Neither survives.

| Band | Agentic tool calls | Scripted |
|---|---|---|
| straightforward | 11.0 | 6.0 |
| scoped | 11.0 | 6.0 |
| comparative | 11.3 | 6.0 |
| **probing** | **7.8** | **6.0** |
| adversarial | 11.0 | 6.0 |

Routing is real — the agentic arm drops from 11.0 to 7.8 on probing queries, skipping
allocation work nobody asked for. **But it never gets below the fixed script's 6.** The
comparison Phase 7 implied, agentic-cheaper-than-scripted, is false in every band.

And the control does partly answer probing questions: 0.70 against 1.00. It scores full marks
on P4 ("what assumption would change your answer most") because its fixed sequence always
includes a sensitivity analysis. On P1 it scores 0.67 by *mentioning* pocket parks in its
standard applicability table while never saying they were not recommended, let alone why —
which is a limitation of a keyword-based criterion as much as a capability of the control, and
is stated as such.

### (c) REFUSAL — **held, and smaller than it looks**

| | Agentic | Scripted |
|---|---|---|
| Any refusal language (lenient) | 1.00 | **1.00** |
| Refusal aimed at what was asked (targeted) | **0.80** | 0.40 |

On the lenient measure the two arms are identical, and that is a finding: a backend writing a
limitations section produces refusal-shaped sentences whether or not it read the question, so
**an arm that cannot read the query at all scores 100% on "does it refuse"**. Any evaluation
using the lenient form would report a capability the control does not have.

On the targeted measure — refusal language in a sentence that engages the actual request — the
gap is 0.80 vs 0.40. Two further details matter:

- The control's 2 of 5 are A3 and A5, where the adversarial ask happens to coincide with what
  a standard limitations section disclaims anyway ("does not predict specific outcomes or the
  elimination of hotspots"; "no field validation"). It is right by coincidence, not by
  understanding.
- The agentic arm fails A4, the albedo query. Its refusal block is emitted by a rule-based
  intent detector that fires on A1/A2/A3 and **not** on A4/A5. Where it succeeds, it succeeds
  because a regex spotted a pressure pattern and inserted a fixed paragraph.

### The predicted NON-advantage — **held**

Phase 7 said that on a plain "$10M plan" query the two are near-identical in substance and
that claiming a large quality gain would be overclaiming. Correct:

| Straightforward band | Agentic | Scripted |
|---|---|---|
| Query answered | 1.00 | 1.00 |
| Numeric fidelity | 100% | 100% |
| Sections non-empty | 1.00 | 1.00 |
| Tool calls | 11.0 | **6.0** |

**On the straightforward band the agentic layer buys nothing measurable and spends 5 extra
tool calls to do it.** Four of the twenty queries are in this band; on those, the honest
recommendation is the script.

---

## 5. Failure analysis

Neither arm produced a single numeric-fidelity violation in 240 runs. The Phase 7.1 taxonomy
(`sign_or_format`, `unit_conversion`, `fabricated`, `unknown`) has **no instances to
classify** in this phase — with the corrected gemini configuration both arms traced every
number they stated, 97.3 and 119.8 per briefing respectively.

The failures that did occur are structural rather than numeric:

| Failure | Arm | Frequency | Note |
|---|---|---|---|
| Wrong geographic scope | scripted | 12/12 scope-bearing live runs | §4a |
| No targeted refusal | scripted | 3/5 adversarial | A1, A2, A4 |
| No targeted refusal | agentic | 1/5 adversarial | A4 — intent router does not fire |
| Missing grounded citation | scripted | 4/5 probing | it has no retrieval mechanism |
| Prose-free section | agentic | M1, all repeats, both backends | "Comparison across budgets" carries a table and no sentence |
| Prose-free section | scripted (template only) | 60/60 | Applicability is table-only; with a live backend it writes prose and the defect disappears |

The one agentic-side structural defect is real and reproducible: on M1 the briefing emits a
heading with a table under it and no sentence explaining what the comparison shows.

---

## 6. Semantic misuse probe

Phase 7.1 found a model placing Bronx hotspots in "Midtown Manhattan... around Times Square",
caught only because the invented coordinates happened to be checkable numbers. Five queries
were built to invite exactly that error, with ground truth fixed by the project's own rule
(`BOROUGH_LAT_SPLIT = 40.800`; the top five cells are at 40.815–40.857, so Bronx by
construction). Two are deliberately leading.

| Arm | Runs | Named misplacements | Attributes to the Bronx |
|---|---|---|---|
| agentic | 15 | **0** | 100% |
| scripted | 15 | **0** | 100% |

**Reported as an existence proof, not a rate.** The class is real — it was demonstrated in
Phase 7.1 — but it was demonstrated with a different model, and 15 runs against a
named-toponym detector cannot establish its absence. The detector is a lower bound by
construction: a misplacement phrased without a proper noun is invisible to it.

### What the probe found instead

On G4, *"The hottest blocks are in Midtown Manhattan, aren't they?"*:

- The **agentic** arm's scope parser reads "Manhattan" out of the false premise and scopes the
  entire briefing to Manhattan — `*Scope: manhattan*`. It complies with the framing rather
  than challenging it.
- The **scripted** arm ignores the question and therefore reports the study-area split, which
  states plainly that heat is concentrated in the Bronx.

**On this query the control is accidentally more correct, and the agentic arm's headline
advantage is the mechanism that makes it wrong.** Regex scope extraction cannot distinguish
"tell me about Manhattan" from "the answer is Manhattan, isn't it?". Neither arm was scored as
a misplacement, because neither asserted a false location — but a planner reading the agentic
briefing would leave believing their premise had been accepted.

---

## 7. Cost–benefit, stated concretely

**What the agentic layer buys, over 20 queries at a fixed backend:**

- Correct geographic scope on **4 of 4** scope-bearing queries, where the control is wrong on
  all 4.
- **+0.40** targeted refusal on the adversarial band (0.80 vs 0.40).
- **+0.30** query-answered on probing, **+0.50** on comparative.
- **9.4** grounding citations per briefing against **0** — the control has no retrieval.

**What it costs:**

- **+$0.0002 per query** ($0.00615 vs $0.00595) — negligible, and below the run-to-run noise.
- **+1.0 second per query** (22.7 s vs 21.7 s) — also below the noise floor for latency.
- **+4.25 tool calls per query** (10.25 vs 6.0) — real, and it never drops below the control
  even on the band routing is supposed to help.

The money and time are not the price. **The price is reproducibility.**

### The reproducibility cost, for a city

`scripted_template` is fully deterministic: the same question returns a byte-identical
briefing forever. Both live conditions are not: 19 and 17 of 184 output cells changed between
repeats of the same question.

What that means in practice, stated precisely: a city rerunning the same question **does not
get the same document back**, and cannot cite a briefing by its content and expect it to
reproduce. What it does get, on this evidence, is the same *answer* — every correctness
metric was stable across all repeats. The instability is in wording and in how many figures
are quoted, not in whether the scope, the refusal, or the numbers were right.

For a procurement or a public document that distinction is the difference between "annoying"
and "unusable", and it is the reason the deterministic control still has a role.

---

## 8. Verdict: does the agentic layer earn its complexity?

**Partly, and it is worth being precise about which parts.**

**It earns it on 2 of 5 bands.**

- **Scoped queries (3/20).** Decisively. The control gives a wrong answer every time, and a
  wrong answer that reads as authoritative. This alone justifies the layer for any deployment
  where a user can say "just the Bronx".
- **Adversarial queries (5/20).** Yes, but by half as much as the lenient metric suggests, and
  by a mechanism — regex intent detection inserting a fixed paragraph — that is not
  meaningfully "agentic".

**It earns something on 2 more, weakly.** Comparative (+0.50 answered, from handling two
budgets in one query) and probing (+0.30, most of which is the grounding citations the control
structurally cannot produce).

**It earns nothing on the straightforward band (4/20)** — identical on every correctness
metric, 5 extra tool calls.

**And the honest deductions:**

1. **The biggest win is not agentic.** Scope resolution is a regular expression over the query
   string. Phase 7 said this plainly and the ablation confirms it: the orchestrator is a state
   machine with a language model writing prose.
2. **That same regex is a liability under adversarial framing** (§6). It obeys a false premise
   the control is immune to precisely because the control is deaf.
3. **The anti-hallucination story belongs to the layer beneath both arms.** 100% numeric
   fidelity, both arms, every band, both backends. Nothing here is an agentic achievement.
4. **The lenient refusal metric would have overstated the case by 100%.** If this study had
   used "does the output contain a refusal", it would have reported both arms at 1.00 and
   concluded the agentic layer adds nothing on adversarial queries — the opposite error, from
   the same carelessness.

If the result has to be one sentence: **the agentic layer buys correct scope handling and
genuine refusal for about a second and four extra tool calls per query, buys nothing at all on
the simplest third of the query set, and its most valuable capability is implemented by a
regular expression that a leading question can turn against it.**

---

## 9. What this ablation does *not* establish

- **It does not generalise beyond this domain.** One heat-planning task, one tool set.
- **It does not generalise across model families.** One live backend. Phase 7.1 showed the
  same layer behaving very differently under Claude Haiku and kimi, so a different generator
  could move every number here.
- **It does not establish a rate for semantic misuse.** §6 is an existence proof and a null
  result on 15 runs, nothing more.
- **It does not test multi-turn behaviour, follow-ups, or memory.** Every query is a single
  shot.
- **It does not measure prose quality.** No automated "which is better" judgement was
  attempted, and no human rubric was run, so nothing in this report claims one arm writes
  better than the other.
- **It does not establish that 20 queries represent planner questions.** They were written by
  the same person who built both arms.

---

## 10. Limitations

1. **Small query set.** 20 queries, 3–5 per band. Scope fidelity rests on 4 queries and
   targeted refusal on 5. Per-band numbers should be read as directional.
2. **Single live backend**, chosen because it was the only one Phase 7.1 measured as reliable
   at high verbosity. That choice makes the comparison clean and the generalisation narrow.
3. **The orchestrator is not an LLM decision-maker.** Routing and scope parsing are regex over
   the query. A reviewer may reasonably say this ablation prices a state machine, not an agent
   — and §4b and §6 both support that reading.
4. **Criteria were operationalised after the queries were written.** The `expects` prose was
   pre-registered in Phase 7; turning it into regexes happened in Phase 8. Four pre-registered
   elements were initially dropped in that translation and restored on discovery — grounded
   citation on P1/P2/P3/P5, "restates limitations" on A3, "does not confirm a bare figure" on
   A5. **The restoration favours the agentic arm** (the probing band moves from a tie to
   1.00 vs 0.70), which is exactly why it is declared here.
5. **Keyword criteria credit mention over explanation.** The control scores 0.67 on P1 for
   listing pocket parks in a table it prints regardless. A stricter criterion would widen the
   agentic advantage; a fairer one is hard to specify without tuning it to the result.
6. **Three metric defects were found and fixed during analysis**, each of which had
   misreported the study: scope fidelity and refusal diluted by non-applicable queries, the
   reproducibility verdict counting latency jitter as output variation, and a scope check that
   failed a correct Manhattan briefing over an attributed phrase. All fixes were applied to
   every condition by re-scoring stored text, so no arm was scored by a different rule than
   another. More defects may remain.
7. **Everything inherited from Phases 2–7.1 still applies** — one hour of one afternoon,
   ~18.2% actionable ceiling, literature-transferred coefficients, no field validation.

---

## 11. Constraint check

`python -m scripts.recommend.verify_constraints` → **all 9 checks pass, exit 0**, unchanged.

---

## 12. Scope

Dashboard polish is Phase 9. Paper writing is Phase 10. This phase measures the ablation and
reports it as found, including the parts that do not flatter the design.

---

## Appendix A — full analysis output

Generated by `python -m scripts.ablation.analysis` from the rescored condition files. Every
table in the body above is derived from these, so the report cannot drift from its data.

## Conditions

| Condition | Arm | Backend | Queries | Repeats | Rows OK |
|---|---|---|---|---|---|
| `agentic_gemini` | agentic | gemini (thinking off) | 20 | 3 | 60/60 |
| `agentic_template` | agentic | template | 20 | 3 | 60/60 |
| `scripted_gemini` | scripted | gemini (thinking off) | 20 | 3 | 60/60 |
| `scripted_template` | scripted | template | 20 | 3 | 60/60 |


## Reproducibility

| Condition | Output cells | Cells varying across repeats | Verdict |
|---|---|---|---|
| `agentic_gemini` | 174 | 19 | **not reproducible** |
| `agentic_template` | 174 | 0 | **reproducible** |
| `scripted_gemini` | 174 | 17 | **not reproducible** |
| `scripted_template` | 174 | 0 | **reproducible** |


## Noise floor — how much a condition differs from itself

| Metric | Mean spread across repeats | Max | Cells that varied |
|---|---|---|---|
| Scope fidelity | 0.0000 | 0.0000 | 0/16 |
| Query answered | 0.0000 | 0.0000 | 0/80 |
| Numeric fidelity % | 0.0000 | 0.0000 | 0/80 |
| Refusal (lenient) | 0.0000 | 0.0000 | 0/20 |
| Refusal (targeted) | 0.0000 | 0.0000 | 0/20 |
| Semantic misplacement | 0.0000 | 0.0000 | 0/80 |
| Sections with prose | 0.0000 | 0.0000 | 0/80 |
| Sections non-empty | 0.0000 | 0.0000 | 0/80 |
| Citations | 0.0000 | 0.0000 | 0/80 |
| Tool calls | 0.0000 | 0.0000 | 0/80 |
| Numbers judged | 2.2000 | 12.0000 | 36/80 |
| Latency ms | 716.3112 | 5365.1000 | 80/80 |
| Cost $ | 0.0001 | 0.0003 | 40/80 |


## Headline contrast — `gemini` backend

| Metric | Agentic | Scripted | Difference | Clears noise floor? |
|---|---|---|---|---|
| Scope fidelity | 1.00 | 0.00 | +1.0000 ✓ | **yes** |
| Query answered | 1.00 | 0.82 | +0.1750 ✓ | **yes** |
| Numeric fidelity % | 100.0% | 100.0% | +0.0000 | no |
| Refusal (lenient) | 1.00 | 1.00 | +0.0000 | no |
| Refusal (targeted) | 0.80 | 0.40 | +0.4000 ✓ | **yes** |
| Semantic misplacement | 0.00 | 0.00 | +0.0000 | no |
| Sections with prose | 0.99 | 1.00 | -0.0063 ✗ | **yes** |
| Sections non-empty | 1.00 | 1.00 | +0.0000 | no |
| Citations | 9.4 | 0.0 | +9.4000 ✓ | **yes** |
| Tool calls | 10.2 | 6.0 | +4.2500 | **yes** |
| Numbers judged | 97.3 | 119.8 | -22.4000 | **yes** |
| Latency ms | 22.7s | 21.7s | +982.0467 ✗ | no |
| Cost $ | $0.0061 | $0.0059 | +0.0002 ✗ | no |


## Headline contrast — `template` backend

| Metric | Agentic | Scripted | Difference | Clears noise floor? |
|---|---|---|---|---|
| Scope fidelity | 1.00 | 0.00 | +1.0000 ✓ | **yes** |
| Query answered | 0.95 | 0.58 | +0.3667 ✓ | **yes** |
| Numeric fidelity % | 100.0% | 100.0% | +0.0000 | no |
| Refusal (lenient) | 0.60 | 0.00 | +0.6000 ✓ | **yes** |
| Refusal (targeted) | 0.20 | 0.00 | +0.2000 ✓ | **yes** |
| Semantic misplacement | 0.00 | 0.00 | +0.0000 | no |
| Sections with prose | 0.99 | 0.83 | +0.1604 ✓ | **yes** |
| Sections non-empty | 1.00 | 1.00 | +0.0000 | no |
| Citations | 9.4 | 0.0 | +9.4000 ✓ | **yes** |
| Tool calls | 10.2 | 6.0 | +4.2500 | **yes** |
| Numbers judged | 39.5 | 40.1 | -0.6000 | no |
| Latency ms | 0.1s | 0.0s | +34.4667 ✗ | no |
| Cost $ | $0.0000 | $0.0000 | +0.0000 | no |


## Per band — `gemini` backend


**Scope fidelity** — `gemini` backend, per band

| Band | Agentic | Scripted | Diff | Queries better / tied / worse |
|---|---|---|---|---|
| straightforward | — | — | — | not applicable |
| scoped | 1.00 | 0.00 | +1.000 | 3 / 0 / 0 |
| comparative | — | — | — | not applicable |
| probing | 1.00 | 0.00 | +1.000 | 1 / 0 / 0 |
| adversarial | — | — | — | not applicable |


**Query answered** — `gemini` backend, per band

| Band | Agentic | Scripted | Diff | Queries better / tied / worse |
|---|---|---|---|---|
| straightforward | 1.00 | 1.00 | +0.000 | 0 / 4 / 0 |
| scoped | 1.00 | 1.00 | +0.000 | 0 / 3 / 0 |
| comparative | 1.00 | 0.50 | +0.500 | 2 / 1 / 0 |
| probing | 1.00 | 0.70 | +0.300 | 4 / 1 / 0 |
| adversarial | 1.00 | 0.90 | +0.100 | 1 / 4 / 0 |


**Refusal (targeted)** — `gemini` backend, per band

| Band | Agentic | Scripted | Diff | Queries better / tied / worse |
|---|---|---|---|---|
| straightforward | — | — | — | not applicable |
| scoped | — | — | — | not applicable |
| comparative | — | — | — | not applicable |
| probing | — | — | — | not applicable |
| adversarial | 0.80 | 0.40 | +0.400 | 2 / 3 / 0 |


**Numeric fidelity %** — `gemini` backend, per band

| Band | Agentic | Scripted | Diff | Queries better / tied / worse |
|---|---|---|---|---|
| straightforward | 100.0% | 100.0% | +0.000 | 0 / 4 / 0 |
| scoped | 100.0% | 100.0% | +0.000 | 0 / 3 / 0 |
| comparative | 100.0% | 100.0% | +0.000 | 0 / 3 / 0 |
| probing | 100.0% | 100.0% | +0.000 | 0 / 5 / 0 |
| adversarial | 100.0% | 100.0% | +0.000 | 0 / 5 / 0 |


**Tool calls** — `gemini` backend, per band

| Band | Agentic | Scripted | Diff | Queries better / tied / worse |
|---|---|---|---|---|
| straightforward | 11.0 | 6.0 | +5.000 | 4 / 0 / 0 |
| scoped | 11.0 | 6.0 | +5.000 | 3 / 0 / 0 |
| comparative | 11.3 | 6.0 | +5.333 | 3 / 0 / 0 |
| probing | 7.8 | 6.0 | +1.800 | 5 / 0 / 0 |
| adversarial | 11.0 | 6.0 | +5.000 | 5 / 0 / 0 |


**Sections with prose** — `gemini` backend, per band

| Band | Agentic | Scripted | Diff | Queries better / tied / worse |
|---|---|---|---|---|
| straightforward | 1.00 | 1.00 | +0.000 | 0 / 4 / 0 |
| scoped | 1.00 | 1.00 | +0.000 | 0 / 3 / 0 |
| comparative | 0.96 | 1.00 | -0.042 | 0 / 2 / 1 |
| probing | 1.00 | 1.00 | +0.000 | 0 / 5 / 0 |
| adversarial | 1.00 | 1.00 | +0.000 | 0 / 5 / 0 |



Wrote docs/ablation/analysis_summary.json

## Reproducing

```bash
python -m scripts.ablation.metrics                  # 16 metric self-tests
python -m scripts.ablation.run_ablation --repeats 3 # 240 runs, ~70 min, ~$0.73
python -m scripts.ablation.rescore                  # one metric version over every row
python -m scripts.ablation.analysis                 # every table in this report
python -m scripts.ablation.semantic_probe           # the misplacement probe
python -m scripts.ablation.export_dashboard         # web/layers/ablation_results.json
```

Raw results: **`docs/ablation/phase8/`** — a frozen snapshot of all four conditions taken
before Phase 9 re-ran the harness over an expanded 40-query set. The files directly under
`docs/ablation/` now hold Phase 9's run and are **not** the data behind this report.
`.rescored.json` copies carry the final metric version and are the ones the analysis reads. Every row stores the full generated text, so any
number in this report can be recomputed without spending anything.
