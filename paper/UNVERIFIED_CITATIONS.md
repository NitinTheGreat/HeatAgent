# Citations that could not be verified — DO NOT USE

Phase 6 established the standard: an anchor in the project's own brief did not check out, and
it was excluded rather than quietly repeated. The same standard applies here. Everything below
was proposed for the paper and is **not** in `refs.bib`.

A citation qualifies for `refs.bib` only if the work exists, the authors and year are right,
**and it says what it is cited for**. The third condition is the one that fails most often.

---

## 1. Santamouris (2014) — the range, not the paper

| | |
|---|---|
| **Status** | Paper verified and **used**; one specific figure **excluded** |
| **The problem** | The project brief cited it for a peak ambient reduction of **0.57–2.3 K per 0.1 albedo**. The paper reports **0.3 K average** and **0.9 K peak**. Repeated searches did not locate a 0.57–2.3 K range in that source. |
| **Resolution** | The verified 0.3 / 0.9 became the cool-roof low and high bounds. The 0.57–2.3 K range appears nowhere in this project. |
| **Recorded in** | `scripts/impact/coefficients.py: UNVERIFIED_ANCHORS`, `docs/PHASE6_REPORT.md` |

This one is listed here even though the paper is cited, because the distinction between
"the source exists" and "the source says this" is exactly what this file is for.

---

## 2. GeoGPT

| | |
|---|---|
| **Status** | **Not verified — do not cite** |
| **Proposed for** | Related work, LLM agents for geospatial workflows |
| **Why not used** | The name is attached to more than one unrelated project in the literature and in industry, and no single canonical work was confirmed within this phase. Citing an ambiguous name is worse than omitting it. |
| **If needed** | Identify the specific paper, confirm authors/venue/year, and confirm it is doing agentic geospatial workflow generation rather than a chat interface. Then add it. |

The related-work section does not depend on it: `li2023autonomousgis` and
`akinboyewa2025giscopilot` cover the same ground and are verified.

---

## 3. "LLM agents for smart city management"

| | |
|---|---|
| **Status** | **Not verified — do not cite** |
| **Proposed for** | Related work |
| **Why not used** | This is a topic, not a citation. No specific work was identified and confirmed. |
| **If needed** | Pick the actual paper meant here and verify it. |

---

## 4. The systematic review — cited, with a caveat on its metadata

| | |
|---|---|
| **Status** | Content verified; **bibliographic details incomplete** |
| **Entry** | `aiheat2026review` |
| **Verified** | The review exists (Elsevier S0195925526000375) and reports mitigation studies at **9%** of the literature and equity evaluation at **5%** — which is what it is cited for. |
| **Not verified** | Full author list, volume, issue and page numbers. |
| **Action before submission** | Fill in the complete record from the publisher page. The claim it supports is sound; the reference line is not yet complete. |

---

## Standing rule for the rewrite

If a sentence in `sections/*.tex` needs a citation that is not in `refs.bib`, the options are
**verify it and add it**, or **cut the sentence**. Adding a plausible-looking reference to
make a sentence work is the failure mode this file exists to prevent — and it is the same
failure mode the paper's own central finding is about.
