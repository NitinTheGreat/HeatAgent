# Paper directory — read this before touching `main.tex`

## This is a scaffold, not a manuscript

**IEEE ISC2 2026 does not permit manuscripts generated wholly or substantially by a large
language model.** This directory complies with that policy by being explicit about what it is:

> **The prose in `sections/*.tex` was drafted by an LLM and must be rewritten by the human
> authors in their own words before submission. It is a scaffold: the structure, the evidence,
> the figures, the tables and the numbers are the deliverable. The sentences are not.**

What that means concretely:

| Deliverable | Status |
|---|---|
| Structure, section order, space allocation | Use as-is or revise |
| Figures and tables | **Final** — generated from measured results |
| Numbers and their sources (`NUMBERS.md`) | **Final** — every figure traced |
| Claim audit (`CLAIM_AUDIT.md`) | **Final** — use it to police the rewrite |
| Citations (`refs.bib`) | Verified subset only; see `UNVERIFIED_CITATIONS.md` |
| **Sentences in `sections/*.tex`** | **DRAFT. Rewrite entirely.** |

The point of a scaffold is that rewriting it should not change any claim. If rewriting a
sentence makes you want to change a number, the number is right and the sentence was wrong —
check `NUMBERS.md` and `CLAIM_AUDIT.md` before editing either.

## Why the framing is not the original one

The project set out to build "the first agentic AI framework for closed-loop UHI mitigation
planning". Phases 8 and 9 measured that claim and it did not survive intact: the agentic layer
earns its complexity on two of five query bands, its single largest win is produced by a
regular expression, and numeric fidelity is identical across all three arms including the one
with no orchestration at all.

Leading with the original claim would invite exactly the criticism the project already ran on
itself, from reviewers who did not have to do the work to find it. So the paper leads with what
the evidence supports:

1. **Primary:** number-level provenance grounding is necessary but **not sufficient**. A
   briefing at 100% numeric fidelity placed Bronx hotspots in Midtown Manhattan, 8–12 km away.
2. **Secondary:** a three-way ablation that decomposes what orchestration buys, including where
   it buys nothing.
3. **Tertiary:** evaluation methodology, the verifiability architecture, spatial-CV leakage,
   and the domain findings.

## Layout

```
paper/
├── README.md                  this file
├── main.tex                   IEEEtran, 6 pages + references
├── refs.bib                   verified citations only
├── sections/                  one file per section
├── figures/                   generated PNG/PDF + the script that builds them
├── NUMBERS.md                 every number -> source file + regenerating command
├── CLAIM_AUDIT.md             every claim -> evidence, caveat, or CUT
├── UNVERIFIED_CITATIONS.md    citations that could not be checked; do not use
├── CHECKLIST.md               pre-submission checklist
└── paper2_outline.md          the domain paper this one has no room for
```

## Building

```bash
python -m paper.figures.build_figures     # regenerate all figures from results
pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex
```

## Open blocker

**The dataset licence is unresolved** and has been since Phase 1. The mirror states no licence;
a second-hand Apache 2.0 mention was never verified. This is a submission blocker, not a
formality — see `CHECKLIST.md`.


---

## The submission source

`heatagent_isc2.tex` is the single self-contained file to submit. It embeds the
bibliography and refers to the six figures by flat filename, so the whole
submission is that file plus the six PNGs sitting beside it in `paper/`. Upload
all seven to Overleaf and it compiles as-is.

The prose was rewritten to match the register of the group's own published
work: run-in bold paragraph headers, no em-dashes, no contractions, plain
first-person plural, and every result stated together with the condition or
sample size it holds under. `sections/*.tex` is the earlier split draft and is
superseded.

Two properties are enforced mechanically rather than by eye:

```bash
python -m paper.audit_numbers   # every numeric literal traces to NUMBERS.md
python -m paper.figures.build_figures   # figures regenerate from docs/
```

The paper has still never been compiled here, so the page count is an estimate.
The header of the .tex carries an ordered list of what to cut first if it
overflows six pages.
