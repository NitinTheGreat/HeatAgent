# HeatAgent — Phase 10 Report: The Paper

Phase 10 writes no experiments. It assembles a conference paper from the evidence Phases 1–9
produced, and where a claim needed evidence that does not exist, the claim was cut rather than
the evidence invented.

Target: **IEEE ISC2 2026**, IEEEtran conference format, 6 pages plus references.

---

## 1. The framing decision, and why the original one was abandoned

The project set out to build *"the first agentic AI framework for closed-loop UHI mitigation
planning."* Phases 8 and 9 measured that claim against a control, and it did not survive:

- the agentic layer earns its complexity on **two of five** query bands;
- its single largest win — scope resolution — is produced by a **regular expression**;
- numeric fidelity is **100% for all three arms**, including the one with no orchestration at
  all, so the anti-fabrication behaviour is not the agents';
- and the system's best capability was **turned against it** by a leading question.

Leading with the original claim would have invited exactly the criticism the project already
ran on itself, from reviewers who did not have to do the work to find it. The paper therefore
leads with what the evidence supports.

| Prominence | Claim | Why it earns the position |
|---|---|---|
| **Primary** | Number-level provenance grounding is **necessary but not sufficient** | A concrete failure at 100% numeric fidelity, with a mechanism and a near-miss analysis. The strongest evidence in the project, and a negative result, which is harder to dismiss |
| **Secondary** | Three-way ablation decomposing what orchestration buys | Controlled, 792 runs, arms sharing tools/ledger/guardrails/generator |
| Tertiary | Evaluation methodology; verifiability architecture; spatial-CV leakage; domain findings | Each supported, none strong enough to headline |

**What the paper does not claim:** first agentic UHI system, first closed-loop planner, first
use of provenance grounding, any rate for semantic misuse, or that the system *prevents*
fabrication. Nine claims were cut; they are listed in `paper/CLAIM_AUDIT.md`.

---

## 2. Structure and space allocation

Space is allocated by evidential strength, not by how much work each phase took. The pipeline
was the largest engineering effort and gets the least space, because it is context for the
contribution rather than the contribution.

| § | Section | Prose words | Rationale |
|---|---|---|---|
| I | Introduction | 423 | Gap, five numbered contributions |
| II | Related Work | 270 | Two closest systems; the integration gap |
| III | System | 204 | **Deliberately compact** — context, not contribution |
| IV | Verifiability Architecture | 206 | Includes the explicit "this is architectural, not agentic" statement |
| V | Evaluation Design | 348 | Includes why the obvious metrics mislead |
| VI | Results | 411 | Table I, Fig 3, Fig 4 |
| VII | **Insufficiency of Numeric Grounding** | 469 | **The central finding** — the largest section |
| VIII | Discussion | 294 | Cost–benefit, domain findings, Table II, Figs 2 and 6 |
| IX | Limitations | 353 | Twelve items, written at length |
| X | Conclusion | 217 | Deflationary on the agentic question |

**Total: 3,195 prose words ≈ 3.4 pages, plus ~2 pages of figures and tables ≈ 5.4 pages**
against a 6-page limit. **This is an estimate.** No LaTeX toolchain was available in this
environment, so the paper has never been compiled — recorded as an author action in
`paper/CHECKLIST.md`.

---

## 3. Figures and tables

All six figures are generated from measured results by `paper/figures/build_figures.py`. None
redraws or recreates data. Built greyscale-first, since the venue prints in greyscale.

| Fig | Content | Source |
|---|---|---|
| 1 | System architecture, verifiability layer drawn beneath all three arms | schematic |
| 2 | Random vs spatial R² across six model families | `model_results.json`, `deep_results.json` |
| 3 | Routing accuracy by band, three arms | `ablation/*.rescored.json` |
| 4 | **Tag-framed vs flat false-premise split** | as above; the cleanest single result |
| 5 | **The Midtown case** — asserted vs actual location, distance annotated | `claude-C2.md` + `get_hotspots` |
| 6 | Cost–benefit with literature-uncertainty bands | `impact_results.json` |

| Table | Content |
|---|---|
| I | Three-way arm comparison |
| II | Model benchmark, random vs spatial R², with the gap |

Tables III and IV from the brief were **cut**: the per-band ablation table duplicated Fig 3,
and the full coefficient library did not earn a page in a 6-page paper. The coefficient
library ships as `docs/coefficients_table.md` and is cited.

### Three legibility defects found by inspecting rendered output

Trusting the plotting code would have shipped all three. Each was found by looking at the PNG:

1. **Fig 1** — hatch fills rendered *behind* the arm labels and made them unreadable; the
   verifiability strip was clipped at both edges.
2. **Fig 4** — the legend covered the 0.88 value label.
3. **Fig 5** — the legend sat on top of the MANHATTAN annotation.

---

## 4. Claim audit

`paper/CLAIM_AUDIT.md` records every claim with its evidence, source, and the caveat that must
travel with it.

| | Count |
|---|---|
| Claims audited | 25 |
| Traceable to a phase report or results file | 25 |
| **Cut for want of evidence** | **9** |
| Flagged as existence proofs, not rates | 2 |
| Flagged as small-sample | 4 |
| Flagged as biased metric | 1 |
| Requiring the "to our knowledge" hedge | 1 |

Two claims are flagged as most likely to drift during the human rewrite:

- **P3** — that the guardrail caught the Midtown error only incidentally. This is an argument
  from how the checks are *defined*, not a measured miss rate. It must not become "the
  guardrails usually miss this".
- **S4** — the 0.25 on flat false premises. It means "one in four, where rules detect none".
  It does not mean "solved".

### Numbers: a self-applied audit

`paper/audit_numbers.py` enforces the paper's own argument on the paper: every numeric literal
in `sections/*.tex` must appear in `NUMBERS.md` or `CLAIM_AUDIT.md`.

The first run flagged 22. Nine were real gaps and are now traced; the rest were parser
artefacts from en-dash ranges (`40.76--40.77` read as `-40.77`) and LaTeX math minus signs.
**95 numbers checked, all traced.**

One gap was worth checking rather than assuming. The limitations section claims the LST
composite is offset 33 days from the ground truth, but the configured Landsat window
(2021-07-15/31) brackets the traverse date, so the claim looked wrong. The cached scene
decision record shows the preferred window found no usable scene and the search widened to
**2021-08-26** — exactly 33 days after 2021-07-24. The claim was correct and is now traced to
the decision record rather than to recollection.

Two other corrections came out of building `NUMBERS.md`:

- The Midtown distance is **7.3–11.3 km** recomputed from stored coordinates, not the "roughly
  8 to 12 km" the Phase 7.1 prose used. The paper uses the recomputed figure.
- I initially flagged the "8× Bronx concentration" as untraceable. **That flag was wrong.**
  8.3× is the ratio of per-cell hotspot rates (14.9% vs 1.8%); the ratio of raw counts is
  14.0×. Both are real, they answer different questions, and the paper says which it means.

---

## 5. Citation verification

Seven external citations were checked against source: the work exists, authors and year are
right, **and it says what it is cited for**.

| Citation | Verified |
|---|---|
| Yi et al. 2025, GSM-UTCI | ✅ arXiv:2507.23000 — confirmed prediction + mitigation and confirmed **non-agentic** |
| Lai et al. 2026, agentic thermal comfort | ✅ arXiv:2604.21787 — agentic, building/neighbourhood scale |
| Li & Ning 2023, Autonomous GIS | ✅ arXiv:2305.06453 |
| Akinboyewa et al. 2025, GIS Copilot | ✅ arXiv:2411.03205, IJDE 2025 |
| Lewis et al. 2020, RAG | ✅ arXiv:2005.11401, NeurIPS 2020 |
| Roberts et al. 2017, block CV | ✅ Ecography 40(8):913–929, DOI 10.1111/ecog.02881 |
| AI extreme-heat systematic review | ⚠️ content verified (9% mitigation, 5% equity); **metadata incomplete** |

**Not used**, recorded in `paper/UNVERIFIED_CITATIONS.md`:

- **GeoGPT** — the name attaches to several unrelated projects; no canonical work confirmed.
  Citing an ambiguous name is worse than omitting it, and related work does not depend on it.
- **"LLM agents for smart city management"** — a topic, not a citation.

Phase 6 set this standard when an anchor in the project's own brief could not be located in
the paper it was attributed to. That exclusion is carried into `refs.bib` as a note on the
Santamouris entry: the paper is cited, the unverifiable range is not.

---

## 6. Open blockers

### ⛔ 1. Dataset licence — unresolved since Phase 1

The mirror states **no licence**; a second-hand Apache 2.0 mention was never verified. This
determines whether the data can be redistributed and what the Data Availability statement may
say. `main.tex` currently ships the conservative option: the data is **not** redistributed and
the terms are stated as unestablished. **It must not be silently upgraded without the written
licence.**

### ⛔ 2. LLM-authorship compliance

IEEE ISC2 2026 does not permit manuscripts wholly or substantially generated by an LLM. The
prose in `sections/*.tex` is an LLM-drafted scaffold and **must be rewritten**. This is stated
in `paper/README.md`, in a banner at the top of every section file, and in `main.tex`.

### ⚠️ 3. Never compiled

No LaTeX toolchain in this environment. Page count is an estimate.

### ⚠️ 4. Anonymisation policy not confirmed

Whether ISC2 2026 is double-blind was not established. If it is, the author block, repository
URL and self-identifying phrasing must be stripped.

---

## 7. What the human authors must do

In order:

1. **Resolve the dataset licence.** It gates the Data Availability statement and the code
   release.
2. **Rewrite every section in your own words.** Use `CLAIM_AUDIT.md` to keep the rewrite from
   drifting past the evidence — especially P3 and S4.
3. **Compile and confirm the page count.** ~5.4 pages estimated; never verified.
4. **Confirm the venue's anonymisation policy** and strip identifying material if needed.
5. **Complete the systematic-review reference** metadata.
6. **Re-run `python -m paper.audit_numbers`** after rewriting. A rewrite is exactly when an
   untraced number gets introduced.
7. **Decide on the second paper.** The domain findings do not fit here and are outlined in
   `paper/paper2_outline.md`, with candidate venues and the additional work each needs — a
   second city being the highest-value addition.

---

## 8. Scope

This phase produced a paper scaffold, not a submission. The evidence, structure, figures,
tables and numbers are the deliverable and are final; the sentences are not. That division is
what makes the artefact compatible with the venue's authorship policy, and it is stated
everywhere it could reasonably be missed.
