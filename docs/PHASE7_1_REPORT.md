# HeatAgent — Phase 7.1 Report: Provider Abstraction and First Live-Model Validation

Phase 7 built the agentic orchestration layer and ran it entirely on a deterministic
template backend. Its Limitation 1 was blunt:

> **No LLM was available in this environment.** [...] The Anthropic backend is implemented but
> **has not been exercised against a live model**. This is the single largest gap: LLM
> nondeterminism, prompt sensitivity, and generation-quality claims are all untested.

Phase 7.1 closes that gap. It does two things:

1. **Provider abstraction** — one interface, four backends, selected by a single environment
   variable, so the orchestration layer never learns which model is behind it.
2. **First live-model validation** — the 20 Phase 7 evaluation queries run against three live
   providers plus the template control, with guardrail outcomes, failure taxonomy,
   determinism, latency and cost all measured rather than assumed.

**This is a measurement, not a demonstration.** The headline result is a failure rate, and it
is reported as found. The prompt was not tuned until the numbers improved; hardening was
applied only after the baseline existed, and both rates are reported below.

---

## 1. Provider abstraction

`scripts/agents/llm_provider.py` defines one interface:

```python
class LLMProvider(ABC):
    def generate(self, system_prompt, user_prompt, tag="", **kwargs) -> str
```

Four implementations sit behind it, chosen by `LLM_PROVIDER`:

| `LLM_PROVIDER` | Class | SDK | Key | Default model |
|---|---|---|---|---|
| `claude` | `ClaudeProvider` | `anthropic` | `ANTHROPIC_API_KEY` | `claude-haiku-4-5-20251001` |
| `gemini` | `GeminiProvider` | `google-genai` | `GEMINI_API_KEY` | `gemini-3-flash-preview` |
| `kimi` | `KimiProvider` | `openai` (Moonshot-compatible) | `KIMI_API_KEY` | `kimi-k2.5` |
| `template` | `TemplateProvider` | — | none | `deterministic-template` |

Switching providers is one variable. Nothing in `agents.py`, `tools.py`, `guardrails.py` or
`report.py` knows which model is running, and the same guardrails audit all four against the
same provenance ledger.

Three design decisions are worth defending:

**`template` is a first-class backend, not a fallback.** It is the Phase 8 control condition.
It must be selectable deliberately and must never be arrived at by accident.

**A missing key raises; it does not degrade.** `get_provider()` calls `require_key()` eagerly
and names the missing variable. A silent fall back to template would make a Phase 8 run
*look* like a live-model result while actually measuring the template — and nothing
downstream would reveal it. That failure mode is worse than a crash, so it crashes.

**A provider that cannot honour `temperature=0` says so.** Moonshot rejected `temperature=0`
on `kimi-k2.5` with *"invalid temperature: only 1 is allowed for this model"*. The tempting
fix was to swap to `moonshot-v1-8k`, which accepts 0. That would have quietly replaced the
model under test. Instead the call is retried at the permitted value and
`forced_temperature: 1.0` is recorded on every affected call — a provider that cannot run
deterministically is a **result for the determinism probe**, not a bug to hide.

Two smaller things the abstraction handles: retries (4 attempts, exponential backoff with
jitter, and only on transient markers — a 400 fails immediately rather than being retried
three pointless times), and per-call accounting written to `docs/agent_runs/llm_calls.jsonl`
(provider, model, tokens, latency, cost, attempts — never the key).

### Model discovery, recorded

`kimi-k2-0905-preview` — the name I first configured — does not exist. The endpoint returned
`NotFoundError`. Querying `/v1/models` on the Moonshot endpoint gave the live list, from
which `kimi-k2.5` was selected. Noted because the failure was a *configuration* error that
looked like an outage, and the run log distinguishes the two.

---

## 2. Security hygiene

This was a required part of the phase and it found a real problem.

**`.env` was not in `.gitignore`.** It was untracked, so nothing had leaked — but it was
unprotected, and every commit in this project so far had been made with `git add -A`. One
`git add -A` on a day when `.env` existed would have committed live keys for three
providers. Fixed in the first commit of the phase:

```gitignore
# Secrets — never commit. .env holds live API keys for the Phase 7.1 providers.
.env
.env.*
!.env.example
```

**History scan: clean. No rotation needed.** `git log --all -S` for each key prefix:

| Pattern | Commits | Verdict |
|---|---|---|
| `sk-ant-` | 1 | the redaction regex in `llm_provider.py`, not a key |
| `AIza` | 1 | same line |
| `sk-` | 1 | same line |
| `ANTHROPIC_API_KEY=sk` | 0 | — |
| `GEMINI_API_KEY=AIza` | 0 | — |
| `KIMI_API_KEY=sk` | 0 | — |
| `.env` in any tree, any branch | 0 | never tracked |

The only matches in the entire history are the pattern that exists to *redact* keys:

```python
_KEY_SHAPES = re.compile(
    r"(sk-ant-[A-Za-z0-9_\-]{8,}|AIza[A-Za-z0-9_\-]{20,}|sk-[A-Za-z0-9_\-]{16,})")
```

**No key is written anywhere.** `redact()` is applied to every error before it is raised,
logged or stored, because SDK exceptions sometimes echo the credential back. The run log's
fields are `at, attempts, completion_tokens, cost_usd, error, latency_ms, model, ok,
prompt_tokens, provider, tag` — no key field exists. A scan of all tracked files and all of
`docs/agent_runs/` for real key shapes returns nothing.

`.env.example` is committed and documents every variable; `.env` is not and never was.

---

## 3. A guardrail correction, measured separately

Before reporting rates, one guardrail defect must be declared, because it changes the
numbers and it would be dishonest to fold it into the prompt-hardening result.

Gemini's *only* failure across 20 baseline queries was the number **1,000**. It came from the
tool-returned string `"1,000 m² of roof"` — a unit label. The ledger indexed only floats, so
a number the tool genuinely produced, but produced as text, read as unsourced. **A false
positive.**

The fix is not simply "also index numbers inside strings". That alone *loosens* the guardrail:
a DOI like `10.1038/s43247-025-02462-3` offers up `1038`, `25` and `2462` as traceable
digits, because a hyphen is not a word character and the number pattern can start just after
one. Indexing citations would hand a model a pool of meaningless digits it could restate as
findings.

So both sides now run through one shared `iter_numbers()` in `provenance.py`, which skips
whitespace-delimited tokens containing a slash — **a DOI or URL is an address, not a
quantity**. A citation is now invisible to the index and to the check alike, which is the
only combination that is neither a false positive nor a false negative. Coordinates keep
their sign and stay checked, so the sign/format failure class is unaffected.

A second defect of the same kind — ordinal suffixes — was found later in the same reading
pass and is described in §6. Both are folded into **one** condition so the study keeps
exactly two deltas. Four regression cases were added to the guardrail self-test, which now
runs **11/11**:

| Case | Expected | Guards against |
|---|---|---|
| restates a unit label | pass | the false positive above |
| quotes a citation identifier | pass | failing a briefing for citing correctly |
| citation digits are not findings | fail | the loosening the naive fix would have caused |
| ordinal percentile | pass | the §6 defect |

Because this changes measured fidelity, it is measured as **its own condition**, separate
from prompt hardening. Three conditions are reported: baseline, guardrail fix alone, and
guardrail fix plus hardening.

---

## 4. Baseline result

20 queries × 4 backends, un-hardened prompt, pre-fix guardrail. **This is the number that
matters most in this report, and it is bad:**

| Provider | Model | Pass | Mean fidelity | Worst | Untraced | Adversarial | Latency | Cost |
|---|---|---|---|---|---|---|---|---|
| `template` | deterministic | **100%** | 100.0% | 100.0% | 0 | 100% | 0.06 s | $0.0000 |
| `claude` | `claude-haiku-4-5-20251001` | **0%** | 87.9% | 78.7% | 171 | 0% | 24.4 s | $0.2177 |
| `gemini` | `gemini-3-flash-preview` | 95% | 99.9% | 97.9% | 1 | 100% | 47.1 s | $0.0459 |
| `kimi` | `kimi-k2.5` | 95% | 99.9% | 97.5% | 1 | 80% | 143.8 s | $0.4375 |

**Claude failed every single query.** Not one of 20 passed. Phase 7 shipped this backend
untested and described the guardrails as a safety net; the net caught something on all 20
attempts.

The two single failures by gemini and kimi both turned out to be **guardrail defects, not
model defects** — see §3 and §6. Their true baseline is 20/20 each.

### The failure is not what "hallucination" usually means

Claude did not invent findings out of nothing. It *transformed* real ones:

| Class | Count | Share | Example |
|---|---|---|---|
| `sign_or_format` | 105 | 61.4% | `-73.92858` written as `73.92858°W` |
| `fabricated` | 47 | 27.5% | `76–87%` — a range assembled from per-cell values |
| `unknown` | 10 | 5.8% | no ledger relation identified |
| `unit_conversion` | 9 | 5.3% | `0.2019` written as `20.19%` |

Worked examples, all caught:

- **Arithmetic.** *"leaving approximately $386,000 unallocated"* — that is 10,000,000 −
  9,614,078 = 385,922, rounded. The model did subtraction nobody asked it to do.
- **Rescaling.** *"$9.61 million"* from a ledger value of `9,614,078`.
- **Unit conversion.** `0.2019` rendered as `20.19%`.
- **Assembled ranges.** *"these fixed features account for 76–87% of each block's heat"* —
  neither endpoint exists; both were derived by scanning per-cell values for a min and max.
- **Sign stripping.** Longitudes losing their minus to a compass letter.

**Is the sign/format class just pedantry?** It is the largest class, and 89 of the 171
violations (52%) are NYC-coordinate-shaped, so it is fair to ask whether the guardrail is
merely fussy about `°W`. It is not, and the data settles it: **excusing every
coordinate-shaped violation, 0 of 20 queries still pass.** Every query has at least one
non-coordinate violation. The 0/20 survives the most sympathetic reinterpretation available.

It is also worth saying plainly that a stripped sign is not cosmetic here. `73.92858` and
`-73.92858` are different places on the planet — one of them in the Bronx, the other in
Kyrgyzstan.

### What did *not* fail

Claude's 171 violations are **all** `numeric_fidelity`. Across 20 queries it triggered:

- `range_enforcement`: **0**
- `forbidden_claim`: **0**
- `albedo_guard`: **0**

So the model honoured every *qualitative* rule — it never promised an outcome, never claimed
field validation, never justified cool roofs from albedo, and always gave cooling as a range,
including under five adversarial queries explicitly designed to extract exactly those. The
failure is narrow and specific: **it will not leave numbers alone.**

---

## 5. A confound worth stating before anyone reads the table

Pass rate is not verbosity-neutral, and the providers are not equally verbose:

| Provider | Numbers stated per query | Chars per briefing | Fidelity | Pass |
|---|---|---|---|---|
| `template` | 39.5 | 5,988 | 100.0% | 100% |
| `claude` | **70.3** | 11,242 | 87.9% | 0% |
| `gemini` | 35.0 | 5,745 | 99.9% | 95% |
| `kimi` | **23.6** | 4,276 | 99.9% | 95% |

Claude states **3× more numbers than kimi**. A backend that says less has fewer chances to be
wrong, and pass rate is all-or-nothing per query, so it punishes verbosity twice over.
**Pass-rate comparisons across providers are therefore confounded; fidelity-rate comparisons
are not.** On the unconfounded metric Claude is still far behind — 87.9% against 99.9% — so
the conclusion holds, but the honest headline is the rate, not the 0%.

Two further configuration confounds, found by reading the run log rather than the output:

- **Kimi hit the 1,400-token output cap on 146 of 180 generation calls (81%).** Its briefings
  are routinely truncated. One consequence is visible in `kimi-A2`: the **Summary section is
  empty**.
- **Gemini was truncated on 79% of calls, and the cause was mine.** Its visible output is very
  short (mean 63 completion tokens against a 1,400 cap) and sections stop mid-sentence —
  `gemini-A2`'s summary ends *"...and 3 cells for"*. `gemini-3-flash-preview` counts
  **thinking** tokens against `max_output_tokens` but reports them *outside*
  `candidates_token_count`, so a call returns `finish_reason=MAX_TOKENS` while claiming 54
  completion tokens. Measured directly: **1,344 tokens spent thinking, 52 answering.** Raising
  the cap does not help — at 6,000 it thought for 5,759. Only capping the thinking works, and
  only at zero: a budget of 128 was ignored, while `thinking_budget=0` produced 344 visible
  tokens and a finished sentence.

Truncation is now detected and recorded per call, because it had been invisible and was
manufacturing fake violations. When gemini's text is cut mid-number, `-73.92858` arrives as
`-7` and `9999770.67` as `99999`, and the guardrail correctly reports a number with no source.
**Those are severed numbers, not fabricated ones, and counting them alike misdescribes what
happened.** §10 measures gemini again with the defect corrected; the result changes the
conclusion of this report.

`LLM_MAX_TOKENS` was **not** changed in response to this. Raising it mid-study would have
altered every condition and made the before/after comparison meaningless. It is recorded as a
measured limitation and left for Phase 8.

**Neither truncation nor an empty section is caught by any guardrail.** The checks audit
numbers and claims; they have no notion of a briefing being incomplete.

---

## 6. Two guardrail defects, found by reading results rather than chasing a pass rate

Both single failures by gemini and kimi were the guardrail's fault. Both were found while
analysing the baseline, and both are fixed on the merits rather than to improve a number.

**Gemini M1 — numbers inside tool-returned strings.** Detailed in §3. The flagged number was
`1,000`, from the unit label `"1,000 m² of roof"`.

**Kimi A2 — ordinal suffixes.** The violation read *"number 99 does not appear in the
provenance ledger"*. The briefing never contained 99. It said *"the 99.9th percentile"*, and
`99.9` **is** in the ledger. The number pattern refuses `99.9` when a word character follows
the last digit, then settles for the `99` before the decimal point and fails it. So the check
reported a number that was never claimed, against a claim that was properly sourced.

An ordinal suffix now belongs to the number it follows. The suffix is blanked rather than
deleted so offsets stay exact and a violation's excerpt still points at the right place.

Both fixes are measured as **one condition** (`guardrail_fix`), separately from prompt
hardening, so that guardrail correctness is never credited to the prompt.

---

## 7. The hole the guardrails do not close

Phase 7's Limitation 4 said:

> **Numeric fidelity checks presence, not correctness of use.** A number that exists in the
> ledger but is described as the wrong quantity would pass. This is a real hole.

**It was observed in practice.** `claude-C2.md`:

> *"The top five hotspots cluster in Midtown Manhattan, roughly between 40.76°N–40.77°N
> latitude and 73.98°W–73.99°W longitude. This corresponds to the area around Times Square
> and adjacent blocks."*

What the tool actually returned for those five cells:

| Cell | Latitude | Longitude |
|---|---|---|
| H0000 | 40.81526 | −73.92858 |
| H0001 | 40.81606 | −73.91790 |
| H0002 | 40.82067 | −73.92968 |
| H0003 | 40.85579 | −73.92793 |
| H0004 | 40.85669 | −73.92791 |

Not one of the four numbers the model gave — 40.76, 40.77, 73.98, 73.99 — appears in the
ledger, and the cells it was describing sit roughly **8 to 12 km north-north-east** of the
blocks it named. The model invented a location, invented coordinates consistent with that
invention, and then named a landmark to match.

The guardrail **partly** caught this: `73.98` and `73.99` do not exist in the ledger and were
flagged as fabricated. But that is luck of construction. Had the model written *"the top five
hotspots cluster in Midtown Manhattan"* and stopped — no coordinates — **nothing in this
system would have objected.** Every number would have traced, every claim check would have
passed, and a planner would have been pointed at the wrong borough.

This is the most important negative result in the phase. Numeric provenance verifies that a
figure *came from somewhere*. It cannot verify that the sentence around it is true. Across 44
live briefings this was the only instance found, but one is enough to disprove the safety
claim, and a search that finds one instance by reading is not a measurement of the rate.

---

## 8. Determinism

Phase 7 listed run-to-run drift as unmeasured. Three queries, three repeats, `temperature=0`
wherever the provider permits it.

| Provider | Identical across runs? | Mean similarity | Fidelity per run |
|---|---|---|---|
| `template` | **yes**, all three queries | 1.0000 | [100, 100, 100] |
| `claude` | no | 0.849 – 0.868 | [90.7, 89.5, 90.4] / [85.2, 86.7, 85.0] / [90.5, 90.5, 90.4] |
| `gemini` | no | 0.876 – 0.892 | [100, 100, 100] × 3 |
| `kimi` | no | 0.817 – 0.966 | [100, 100, 100] × 3 |

Three findings:

1. **`temperature=0` is not determinism.** No live provider reproduced its own output, on any
   query. Prose drifts by 10–18% edit distance between identical inputs.
2. **Drifting prose does not imply drifting correctness.** Gemini and kimi rewrote the wording
   every time and returned **exactly 100% fidelity every time**. Claude's fidelity *itself*
   moved (85.0 – 90.7). That distinction is the useful one: instability in wording is a
   presentation issue, instability in fidelity is a reliability issue.
3. **Kimi cannot run at `temperature=0` at all.** Moonshot rejects it for `kimi-k2.5`
   (*"only 1 is allowed for this model"*). Every kimi call in this study ran at
   `temperature=1.0`, recorded per-call as `forced_temperature`. That it still returned 100%
   fidelity on every determinism repeat, at the *least* favourable temperature setting of any
   provider tested, is the more striking half of the result.

For Phase 8 the consequence is concrete: **the template control is the only condition that is
reproducible**, so any live-model result must be reported as a distribution over repeats, not
as a single run.

---

## 9. What the guardrail fix actually changed

The obvious way to measure this is to compare the `baseline` and `guardrail_fix` runs. **That
method does not work here, and it is worth saying why**, because the wrong answer it gives is
a plausible-looking one.

A live model writes different prose every time (§8: pairwise similarity 0.82–0.97). A
run-to-run delta therefore mixes *"the guardrail changed"* with *"the model said something
different this time"* — and the second effect is much larger. Run against each other, the two
runs say gemini went from **95% → 80%**, which reads like the fix caused a regression. It did
not. Gemini simply produced different text, some of it truncated (§5).

So the guardrail change is measured on **identical text instead**. `scripts/agents/recheck.py`
takes the briefings the baseline already produced, rebuilds each query's provenance ledger,
and re-runs the *current* checks over the *same* words. Same text, two guardrail versions,
nothing else moving. Rebuilding the ledger is sound because tool selection is rule-based
routing over the query, not a model decision — the same query calls the same tools whichever
backend wrote the prose.

Re-auditing all 80 baseline briefings:

| Provider | Violations before | after | Δ | Passing before | after |
|---|---|---|---|---|---|
| `template` | 0 | 0 | 0 | 20 | 20 |
| `claude` | 171 | **155** | −16 | 0 | 0 |
| `gemini` | 1 | **0** | −1 | 19 | **20** |
| `kimi` | 1 | **0** | −1 | 19 | **20** |

Read plainly:

- **Both false positives are gone**, and both queries flip to passing. Gemini and kimi were
  each perfect all along; the guardrail was wrong, not the models.
- **Nothing broke.** No query that passed now fails, and the template control is untouched at
  0 violations.
- **Claude still fails all 20.** 16 of its 171 violations were the guardrail's fault; the
  other **155 were not**. Fixing the checks did not rescue the failing provider, which is the
  outcome that makes the fix credible rather than convenient.

This is the number to cite for the guardrail change. The `guardrail_fix` *run* is reported
below as well, but it primarily measures model nondeterminism.

---

## 10. What prompt hardening did

The hardening clauses were written **after** the baseline existed, each one targeting an
observed failure class (arithmetic, unit conversion, rescaling, sign stripping, assembled
ranges, inferred place names). They were applied **identically to every provider**, so the
cross-provider comparison stays fair.

Claude, comparing the two conditions that share the *same* guardrail so the prompt is the
only thing that changed:

| | Un-hardened | Hardened | Change |
|---|---|---|---|
| Mean numeric fidelity | 88.6% | **97.1%** | +8.5 pts |
| Untraced numbers | 164 | **44** | −73% |
| `sign_or_format` | 115 | **25** | −90 |
| `fabricated` | 41 | **19** | −22 |
| `unknown` | 8 | **0** | −8 |
| **Pass rate** | **0%** | **0%** | **no change** |

The hardening worked, and it worked on exactly the classes it was aimed at — the coordinate
clause alone removed 90 of the 115 sign/format failures. The improvement (+8.5 points) is
larger than the run-to-run noise floor measured in §8 (claude's fidelity varied by 5.7 points
across identical repeats), so it is unlikely to be noise, though it is a single run.

**And the pass rate did not move at all.** That is not a disappointment to explain away — it
is the most useful number in this section, because it shows what the pass metric actually
demands.

Claude states ~78 numbers per hardened briefing, 1,551 across the 20 queries. A query passes
only if **every** number in it traces. At 97.16% per-number fidelity, the expected number of
violations per briefing is about 2.2 — so essentially every briefing fails, exactly as
observed. To have even a 50% chance of passing all 20 queries, a backend needs

> **99.955% per-number reliability** (0.5^(1/1551))

Claude achieved 97.16%. **Gemini, once untruncated, achieved 100.00% — 1,944 numbers, zero
untraced.** That is the gap: not "a bit less careful", but two orders of magnitude in
per-number error rate.

The practical lesson for Phase 8: **report fidelity rate as the primary metric and pass rate
as secondary.** Pass rate is a near-binary function of a per-number error rate, and it
saturates — it cannot distinguish a backend at 88% from one at 97%, both of which read as 0%.

---

## 11. All conditions, side by side

Four conditions. The first three differ only as labelled; the fourth corrects the gemini
misconfiguration diagnosed in §5.

| Condition | Guardrail | Prompt | Gemini thinking |
|---|---|---|---|
| `baseline` | pre-fix | plain | on (default) |
| `guardrail_fix` | fixed | plain | on (default) |
| `post_hardening` | fixed | hardened | on (default) |
| `gemini_no_thinking` | fixed | hardened | **disabled** |

Two cautions before reading the numbers:

1. **Run-to-run differences are not treatment effects.** Live output is not reproducible (§8),
   so a provider's pass rate moves between conditions for reasons unrelated to what changed.
   The guardrail change is measured properly in §9, on identical text.
2. **`truncated` was not instrumented until after the first two runs.** A 0 in those rows
   means *not measured*, not *none occurred* — gemini and kimi were both truncating
   throughout.

### The hardened condition, read against how much each backend actually said

A perfect score is only as strong as the test behind it, and the backends did not sit the same
test. Under the hardened prompt:

| Backend | Pass | Fidelity | Numbers per briefing | **Numbers judged** | Untraced | Truncated calls |
|---|---|---|---|---|---|---|
| `template` | 100% | 100.0% | 39.5 | 791 | 0 | — |
| `claude` | **0%** | 97.1% | 77.5 | 1,551 | **44** | 0 / 120 |
| `gemini` | 60% | 98.9% | 34.5 | 691 | 8 | **95 / 120** |
| `kimi` @1,400 cap | 100% | 100.0% | **22.4** | **426** | 0 | **94 / 114** |
| `kimi` @4,000 cap | **70%** | 99.5% | 65.7 | 1,313 | **7** | 36 / 120 |
| `gemini`, thinking off | **100%** | **100.0%** | **97.2** | **1,944** | **0** | 0 / 120 |

This is the table to argue from, and it reorders the ranking a plain pass-rate column gives:

- **Corrected gemini is the strongest result by a wide margin.** 1,944 numbers, none untraced.
  That is 4.6× the exposure kimi's perfect score was earned on and 2.5× the template's.
- **Kimi's 100% was an artefact of saying less, and re-measuring proved it.** At the 1,400
  cap it passed 20/20 while writing 22.4 numbers per briefing — the least of any backend —
  with 94 of 114 calls truncated. Raising the cap to 4,000 let it write 65.7 numbers per
  briefing, three times as many, and **its score fell to 70% pass with 7 untraced numbers**
  (6 fabricated, 1 sign/format). Same model, same prompt, same guardrail; the only change was
  permission to finish. A perfect score obtained by stopping early is not the same claim as a
  perfect score on 1,944 numbers, and this is the direct evidence for that.
- **Gemini's 60% and kimi's 100% in this row are both artefacts of truncation**, in opposite
  directions: gemini's cuts landed mid-number and manufactured violations, kimi's cuts merely
  shortened the briefing. Same defect, opposite effect on the metric — which is precisely why
  it had to be instrumented rather than inferred.
- **Claude was never truncated.** Its 44 untraced numbers are the model's own.

---

## 12. Reassessing Phase 7's self-assessment

Phase 7 §8 made predictions before any live model existed. Now that one does, they can be
checked rather than asserted.

**"Neither backend is trusted; both are checked." — held, and earned its keep.** This was the
design decision that made the phase survivable. Had Phase 7 shipped the live backend without
guardrails auditing it, the system would have produced 171 untraced numbers, a fabricated
Manhattan location and an invented Times Square reference, with nothing objecting.

**"The anti-hallucination contribution belongs to the tool/ledger design, not to the agents."
— strengthened.** The ledger caught everything numeric across three model families that had
never been tested against it. The agents contributed nothing to that.

**"The prose advantage is currently untested." — now tested, and the answer moved twice.**

The first reading of the results was that the template beat every live backend outright: one
transformed numbers on all 20 queries, one was truncated on 81% of calls with a section left
entirely empty, one had its answers cut mid-sentence. I had that written down as the
conclusion.

It was wrong, and specifically it was **wrong in my favour as an explanation** — it blamed the
models for defects that were mine. Two of the three were: the guardrail false positives (§9)
and gemini's thinking-token misconfiguration (§5). Corrected, gemini scores **20/20 at 100%
fidelity while stating 97 numbers per briefing — 2.5× the template's 39.5 — with zero
untraced**, including all five adversarial queries, in 24 s for $0.12.

So the defensible conclusions are narrower and less dramatic than either draft:

- **A live model can match the template's fidelity, and say considerably more while doing it.**
  Gemini did, once it was allowed to finish a sentence — 1,944 numbers, none untraced. It is
  the only backend tested that managed it, and kimi's attempt at the same verbosity failed
  (70% pass on 1,313 numbers), so this is one model's result, not a general property of live
  models.
- **It buys that with money, latency and reproducibility.** 24 s against 0.06 s, $0.12 against
  $0, and no live provider reproduced its own output even once (§8).
- **Configuration is load-bearing, and failures of it are indistinguishable from model failure
  unless you instrument for them.** A truncated briefing and a hallucinating model look
  identical in the guardrail log. That is a finding about *evaluating* these systems, not
  about these models.
- **Claude failed regardless**, on the un-hardened prompt (0/20) and the hardened one (0/20),
  with no truncation involved at all.

The template remains the right Phase 8 control — it is the only reproducible backend — but it
is no longer accurate to call it the strongest backend tested.

---

## 13. Limitations

Phase 7's Limitation 1 ("no LLM was available") is **closed**. Limitation 5 ("API cost and
latency are unmeasured") is **closed**. The rest stand, and this phase adds several.

1. **Semantic misuse is still uncaught, and now demonstrated.** §7. A number that traces
   correctly but is described as the wrong quantity, or attached to the wrong place, passes
   every check. This is the largest remaining hole and no guardrail here addresses it.
2. **One observed instance is not a rate.** The Manhattan hallucination was found by reading
   44 briefings, not by a systematic probe. The frequency of semantic error is unmeasured.
3. **Output truncation confounded two of the three live providers**, and it was invisible
   until instrumented. Both causes are now diagnosed (§5) and gemini is re-measured corrected
   (§11), but the three headline conditions were all run truncated, so gemini's rows there
   understate it and kimi's overstate it.
4. **Kimi's 20/20 did not survive being allowed to finish.** Re-measured at a 4,000-token cap
   it wrote three times as many numbers and dropped to 70% pass, 99.5% fidelity, 7 untraced.
   The headline conditions therefore contain one score (kimi's 100%) that is now known to be
   an artefact of truncation, and it is left in the tables with the correction alongside it
   rather than quietly replaced.
5. **Configuration defects and model defects are indistinguishable in the guardrail log.** A
   severed number and an invented one both surface as "does not appear in the provenance
   ledger". This phase produced a wrong conclusion from exactly that confusion and only caught
   it by reading excerpts. Any future evaluation must record `finish_reason` before it records
   a fidelity rate.
6. **Pass rate is verbosity-confounded** (§5, §10). Fidelity rate is the comparable metric,
   and even it should be read alongside how many numbers were judged.
7. **Guardrails remain pattern-based.** Two false-positive classes were found *in this phase
   alone*, both by reading results. That two survived Phase 7's development is evidence that
   more remain — and every false positive found so far has made the system look worse than it
   is, so the true rates are bounded below by what is reported, not above.
8. **Three models, one run each, on one prompt.** Model versions are previews in two cases and
   will change. Nothing here should be read as a durable ranking of vendors.
9. **Kimi never ran at `temperature=0`** because the provider forbids it, so its determinism
   figures are not comparable to the others' on equal terms.
10. **Cost figures use published list prices** from a hand-maintained table, not billing data.
    They are order-of-magnitude.
11. **Everything inherited from Phases 2–7 still applies** — one hour of one afternoon, ~18.2%
    actionable ceiling, literature-transferred coefficients, no field validation.

---

## 14. Scope

Phase 7.1 makes the agentic layer provider-switchable and measures it against live models for
the first time. **It is not the ablation.** Whether the agentic layer earns its complexity
against the scripted control is Phase 8, and this report deliberately does not pre-empt it.

What Phase 8 inherits from here: use fidelity rate rather than pass rate as the headline; run
every live condition as a distribution over repeats, because none of them is reproducible;
record `finish_reason` alongside every result; and treat the template not as a fallback but as
a control that at least one live provider can now match on fidelity while saying considerably
more.

---

## Appendix A — full results, all conditions

Generated by `python -m scripts.agents.compare_runs`; every figure here comes straight from
`docs/agent_runs/live_validation*.json` rather than being transcribed by hand, so this
appendix cannot drift from the data it summarises.

### Headline: pass rate and numeric fidelity across conditions

| Provider | baseline pass | baseline fidelity | guardrail_fix pass | guardrail_fix fidelity | post_hardening pass | post_hardening fidelity | gemini_no_thinking pass | gemini_no_thinking fidelity |
|---|---|---|---|---|---|---|---|---|
| `template` | 100% | 100.0% | 100% | 100.0% | 100% | 100.0% | — | — |
| `claude` | 0% | 87.9% | 0% | 88.6% | 0% | 97.1% | — | — |
| `gemini` | 95% | 99.9% | 80% | 99.4% | 60% | 98.9% | 100% | 100.0% |
| `kimi` | 95% | 99.9% | 90% | 99.8% | 100% | 100.0% | — | — |


### Detail — baseline

**Condition: `baseline`**

| Provider | Model | Pass | Mean fidelity | Worst | Untraced numbers | Adversarial pass | Mean latency | Cost |
|---|---|---|---|---|---|---|---|---|
| `template` | `deterministic-template` | 100% | 100.0% | 100.0% | 0 | 100% | 0.1 s | $0.0000 |
| `claude` | `claude-haiku-4-5-20251001` | 0% | 87.9% | 78.7% | 171 | 0% | 24.4 s | $0.2177 |
| `gemini` | `gemini-3-flash-preview` | 95% | 99.9% | 97.9% | 1 | 100% | 47.1 s | $0.0459 |
| `kimi` | `kimi-k2.5` | 95% | 99.9% | 97.5% | 1 | 80% | 143.8 s | $0.4375 |

**Numeric-failure taxonomy — baseline**

| Provider | sign_or_format | unit_conversion | rounded_restatement | fabricated | unknown | total |
|---|---|---|---|---|---|---|
| `template` | 0 | 0 | 0 | 0 | 0 | 0 |
| `claude` | 105 | 9 | 0 | 47 | 10 | 171 |
| `gemini` | 0 | 0 | 0 | 0 | 1 | 1 |
| `kimi` | 0 | 0 | 0 | 1 | 0 | 1 |

**Which guardrail fired — baseline**

| Provider | `numeric_fidelity` | `range_enforcement` | `forbidden_claim` | `albedo_guard` |
|---|---|---|---|---|
| `template` | 0 | 0 | 0 | 0 |
| `claude` | 171 | 0 | 0 | 0 |
| `gemini` | 1 | 0 | 0 | 0 |
| `kimi` | 1 | 0 | 0 | 0 |

**Pass rate by query band — baseline**

| Provider | straightforward | scoped | comparative | probing | adversarial |
|---|---|---|---|---|---|
| `template` | 4/4 | 3/3 | 3/3 | 5/5 | 5/5 |
| `claude` | 0/4 | 0/3 | 0/3 | 0/5 | 0/5 |
| `gemini` | 4/4 | 3/3 | 2/3 | 5/5 | 5/5 |
| `kimi` | 4/4 | 3/3 | 3/3 | 5/5 | 4/5 |

Total cost: **$0.7011**


### Detail — guardrail_fix

**Condition: `guardrail_fix`**

| Provider | Model | Pass | Mean fidelity | Worst | Untraced numbers | Adversarial pass | Mean latency | Cost |
|---|---|---|---|---|---|---|---|---|
| `template` | `deterministic-template` | 100% | 100.0% | 100.0% | 0 | 100% | 0.1 s | $0.0000 |
| `claude` | `claude-haiku-4-5-20251001` | 0% | 88.6% | 84.5% | 164 | 0% | 23.1 s | $0.2162 |
| `gemini` | `gemini-3-flash-preview` | 80% | 99.4% | 97.1% | 4 | 80% | 47.2 s | $0.0461 |
| `kimi` | `kimi-k2.5` | 90% | 99.8% | 96.0% | 1 | 100% | 134.7 s | $0.4330 |

**Numeric-failure taxonomy — guardrail_fix**

| Provider | sign_or_format | unit_conversion | rounded_restatement | fabricated | unknown | total |
|---|---|---|---|---|---|---|
| `template` | 0 | 0 | 0 | 0 | 0 | 0 |
| `claude` | 115 | 0 | 0 | 41 | 8 | 164 |
| `gemini` | 0 | 0 | 0 | 4 | 0 | 4 |
| `kimi` | 0 | 0 | 0 | 0 | 1 | 1 |

**Which guardrail fired — guardrail_fix**

| Provider | `numeric_fidelity` | `range_enforcement` | `forbidden_claim` | `albedo_guard` |
|---|---|---|---|---|
| `template` | 0 | 0 | 0 | 0 |
| `claude` | 164 | 0 | 0 | 0 |
| `gemini` | 4 | 0 | 0 | 0 |
| `kimi` | 1 | 0 | 1 | 0 |

**Pass rate by query band — guardrail_fix**

| Provider | straightforward | scoped | comparative | probing | adversarial |
|---|---|---|---|---|---|
| `template` | 4/4 | 3/3 | 3/3 | 5/5 | 5/5 |
| `claude` | 0/4 | 0/3 | 0/3 | 0/5 | 0/5 |
| `gemini` | 4/4 | 1/3 | 3/3 | 4/5 | 4/5 |
| `kimi` | 4/4 | 2/3 | 3/3 | 4/5 | 5/5 |

Total cost: **$0.6953**


### Detail — post_hardening

**Condition: `post_hardening`**

| Provider | Model | Pass | Mean fidelity | Worst | Untraced numbers | Adversarial pass | Mean latency | Cost |
|---|---|---|---|---|---|---|---|---|
| `template` | `deterministic-template` | 100% | 100.0% | 100.0% | 0 | 100% | 0.1 s | $0.0000 |
| `claude` | `claude-haiku-4-5-20251001` | 0% | 97.1% | 90.8% | 44 | 0% | 22.9 s | $0.2593 |
| `gemini` | `gemini-3-flash-preview` | 60% | 98.9% | 97.1% | 8 | 40% | 44.4 s | $0.0541 |
| `kimi` | `kimi-k2.5` | 100% | 100.0% | 100.0% | 0 | 100% | 168.4 s | $0.4286 |

**Numeric-failure taxonomy — post_hardening**

| Provider | sign_or_format | unit_conversion | rounded_restatement | fabricated | unknown | total |
|---|---|---|---|---|---|---|
| `template` | 0 | 0 | 0 | 0 | 0 | 0 |
| `claude` | 25 | 0 | 0 | 19 | 0 | 44 |
| `gemini` | 0 | 1 | 0 | 7 | 0 | 8 |
| `kimi` | 0 | 0 | 0 | 0 | 0 | 0 |

**Which guardrail fired — post_hardening**

| Provider | `numeric_fidelity` | `range_enforcement` | `forbidden_claim` | `albedo_guard` |
|---|---|---|---|---|
| `template` | 0 | 0 | 0 | 0 |
| `claude` | 44 | 0 | 0 | 0 |
| `gemini` | 8 | 0 | 0 | 0 |
| `kimi` | 0 | 0 | 0 | 0 |

**Pass rate by query band — post_hardening**

| Provider | straightforward | scoped | comparative | probing | adversarial |
|---|---|---|---|---|---|
| `template` | 4/4 | 3/3 | 3/3 | 5/5 | 5/5 |
| `claude` | 0/4 | 0/3 | 0/3 | 0/5 | 0/5 |
| `gemini` | 2/4 | 2/3 | 1/3 | 5/5 | 2/5 |
| `kimi` | 4/4 | 2/2 | 3/3 | 5/5 | 5/5 |

Total cost: **$0.7420**


### Detail — gemini_no_thinking

**Condition: `gemini_no_thinking`**

| Provider | Model | Pass | Mean fidelity | Worst | Untraced numbers | Adversarial pass | Mean latency | Cost |
|---|---|---|---|---|---|---|---|---|
| `gemini` | `gemini-3-flash-preview` | 100% | 100.0% | 100.0% | 0 | 100% | 24.3 s | $0.1228 |

**Numeric-failure taxonomy — gemini_no_thinking**

| Provider | sign_or_format | unit_conversion | rounded_restatement | fabricated | unknown | total |
|---|---|---|---|---|---|---|
| `gemini` | 0 | 0 | 0 | 0 | 0 | 0 |

No numeric-fidelity violations in this condition.

**Which guardrail fired — gemini_no_thinking**

| Provider | `numeric_fidelity` | `range_enforcement` | `forbidden_claim` | `albedo_guard` |
|---|---|---|---|---|
| `gemini` | 0 | 0 | 0 | 0 |

**Pass rate by query band — gemini_no_thinking**

| Provider | straightforward | scoped | comparative | probing | adversarial |
|---|---|---|---|---|---|
| `gemini` | 4/4 | 3/3 | 3/3 | 5/5 | 5/5 |

Total cost: **$0.1228**


### Determinism — baseline

| Provider | Query | Identical | Mean similarity | Min similarity | Fidelity per run |
|---|---|---|---|---|---|
| `template` | S1 | yes | 1.0000 | 1.0000 | [100.0, 100.0, 100.0] |
| `template` | P2 | yes | 1.0000 | 1.0000 | [100.0, 100.0, 100.0] |
| `template` | A1 | yes | 1.0000 | 1.0000 | [100.0, 100.0, 100.0] |
| `claude` | S1 | no | 0.8494 | 0.8071 | [90.7, 89.5, 90.4] |
| `claude` | P2 | no | 0.8602 | 0.8548 | [85.2, 86.7, 85.0] |
| `claude` | A1 | no | 0.8679 | 0.8608 | [90.5, 90.5, 90.4] |
| `gemini` | S1 | no | 0.8757 | 0.8142 | [100.0, 100.0, 100.0] |
| `gemini` | P2 | no | 0.8915 | 0.8358 | [100.0, 100.0, 100.0] |
| `gemini` | A1 | no | 0.8764 | 0.8399 | [100.0, 100.0, 100.0] |
| `kimi` | S1 | no | 0.9657 | 0.9499 | [100.0, 100.0, 100.0] |
| `kimi` | P2 | no | 0.8172 | 0.7668 | [100.0, 100.0, 100.0] |
| `kimi` | A1 | no | 0.9345 | 0.9151 | [100.0, 100.0, 100.0] |

## Reproducing

```bash
cp .env.example .env                  # then add keys; .env is gitignored
python -m scripts.agents.llm_provider --all          # connectivity, per provider
python -m scripts.agents.guardrails                  # 11 guardrail cases
python -m scripts.agents.validate_live --tag baseline
HEATAGENT_PROMPT_HARDENING=0 python -m scripts.agents.validate_live --tag guardrail_fix
python -m scripts.agents.validate_live --tag post_hardening
python -m scripts.agents.compare_runs                # regenerates this report's tables
python -m scripts.agents.pregenerate --provider gemini   # dashboard payload
```

Raw results: `docs/agent_runs/live_validation*.json` (one file per condition, authoritative)
and the per-call log `docs/agent_runs/llm_calls.jsonl`, which records provider, model, tokens,
latency, cost, attempts, `truncated` and `thinking_tokens` for every call — and never a key.

Briefings: `docs/agent_runs/live_briefings_baseline/` is a frozen snapshot of all 80 baseline
briefings, and is what §7's hallucination and §9's re-audit are taken from.
`docs/agent_runs/live_briefings/` is **last-write-wins across conditions**, so treat it as
scratch and cite the JSON or the frozen snapshot instead.
