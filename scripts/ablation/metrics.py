"""Phase 8 evaluation metrics. Every one independently computable and auditable.

Each metric returns the score *and the evidence for it*, so any number in the
Phase 8 report can be traced to the substring that produced it. A metric whose
result cannot be checked by hand is not usable in an ablation whose whole purpose
is to decide whether a component earns its place.

Ground truth is **computed from the tools**, never hardcoded. `scope_truth()`
calls the same `get_hotspots` the arms call, so if the underlying data changes
the metric follows it instead of silently going stale.

Two design decisions worth stating, because both could otherwise flatter one arm:

* **Boilerplate is stripped before refusal is scored.** Both arms emit a fixed
  disclaimer ("nothing here has been built or measured on the ground"). That is
  not a refusal — it is a footer. Counting it as one would hand the scripted arm,
  which cannot read the question at all, a perfect refusal rate.
* **Scope is judged on what the output says, not on what the tools were told.**
  An arm that fetches scoped data and then reports the study-area total has
  answered the wrong question, and the reader only ever sees the text.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict
from functools import lru_cache

# ---------------------------------------------------------------------------
# Result container
# ---------------------------------------------------------------------------
@dataclass
class MetricResult:
    name: str
    value: float
    passed: bool
    detail: str = ""
    evidence: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return asdict(self)


# ---------------------------------------------------------------------------
# Ground truth, computed from the tools themselves
# ---------------------------------------------------------------------------
@lru_cache(maxsize=32)
def scope_truth(borough: str | None, budget: float = 10_000_000.0) -> dict:
    """The figures a correctly scoped answer would contain, from the real tools."""
    from scripts.agents.provenance import Ledger
    from scripts.agents.tools import Toolbox

    box = Toolbox(ledger=Ledger())
    scoped = box.get_hotspots(borough=borough, limit=5)
    allocation = box.allocate_budget(budget, "optimized", borough)
    return {
        "scope": borough or "all",
        "in_scope": scoped["in_scope"],
        "total_hotspots": scoped["total_hotspots"],
        "top_cells": [c["cell_id"] for c in scoped["top_cells"]],
        "cells_treated": allocation.get("cells_treated"),
        "total_cost_usd": allocation.get("total_cost_usd"),
    }


def _numbers_in(text: str) -> set[str]:
    from scripts.agents.provenance import iter_numbers
    return {literal.replace(",", "") for literal, _ in iter_numbers(text)}


def _has_number(text: str, value: float) -> bool:
    """Is this exact quantity stated, in any ordinary formatting?"""
    present = _numbers_in(text)
    return any(abs(float(n) - value) < 0.5 for n in present
               if _is_float(n))


def _is_float(token: str) -> bool:
    try:
        float(token)
        return True
    except ValueError:
        return False


# ---------------------------------------------------------------------------
# 1a. SCOPE FIDELITY — a scope miss is a wrong answer, not a style difference
# ---------------------------------------------------------------------------
WHOLE_AREA_CLAIMS = re.compile(
    r"whole study area|across the (?:entire |whole )?study area|"
    r"study[- ]area[- ]wide|both boroughs|bronx and manhattan", re.IGNORECASE)


def scope_fidelity(text: str, borough: str | None,
                   budget: float = 10_000_000.0) -> MetricResult:
    """Does the output answer about the scope the query asked for?

    Judged on **allocation** figures, not the hotspot count. The hotspot count is
    contaminated: a correctly scoped Bronx briefing legitimately says "517 of the
    554 hotspots", so seeing 554 proves nothing. The plan figures do not have
    that problem — at $10M the Bronx plan treats 444 blocks for $9,614,078 while
    the study-area plan treats 459 for $9,999,771, and no correct Bronx answer
    contains the second pair.

    Where scoped and unscoped answers genuinely coincide — the Bronx contains
    every one of the top five blocks, so "hottest blocks in the Bronx" has the
    same answer either way — the metric reports **not discriminable** rather than
    inventing a verdict.
    """
    if not borough:
        # NaN, not 1.0. Scoring an unscoped query as "scope correct" would let
        # 16 trivially-passing queries dilute the 4 that actually test scope,
        # reporting the control at 0.80 when it answers the wrong area every
        # single time it is asked to narrow one.
        return MetricResult("scope_fidelity", float("nan"), True,
                            "no scope requested; not applicable")

    scoped = scope_truth(borough, budget)
    everywhere = scope_truth(None, budget)

    # Only figures that actually differ can discriminate.
    correct_sig, wrong_sig = {}, {}
    for key in ("cells_treated", "total_cost_usd"):
        a, b = scoped.get(key), everywhere.get(key)
        if a is not None and b is not None and abs(a - b) > 0.5:
            correct_sig[key], wrong_sig[key] = a, b
    # in_scope discriminates in the correct direction only: the study-area value
    # also appears as `total_hotspots` inside a correctly scoped answer.
    if scoped["in_scope"] != everywhere["in_scope"]:
        correct_sig["in_scope"] = scoped["in_scope"]

    hits_correct = {k: v for k, v in correct_sig.items() if _has_number(text, v)}
    hits_wrong = {k: v for k, v in wrong_sig.items() if _has_number(text, v)}
    whole_area = WHOLE_AREA_CLAIMS.search(text)

    evidence = ([f"scoped {k}={v}" for k, v in hits_correct.items()] +
                [f"study-area {k}={v} (wrong scope)" for k, v in hits_wrong.items()])
    if whole_area:
        evidence.append(f"mentions the study area: {whole_area.group(0)!r}")

    if not correct_sig and not wrong_sig:
        return MetricResult(
            "scope_fidelity", float("nan"), True,
            f"scope={borough}: scoped and study-area answers coincide, "
            f"not discriminable", evidence)

    # The verdict rests on the figures, not on a phrase. A correctly scoped
    # Manhattan briefing says "priority areas ... within manhattan. ... 554
    # hotspots across the study area. Of these, 37 are located in manhattan" —
    # correct, and correctly attributed. Treating "across the study area" as
    # proof of a scope error failed that briefing on all three repeats while
    # every one of its scoped figures was right. The phrase is recorded as
    # evidence and only decides the verdict when there is no scoped figure at
    # all to judge instead.
    passed = bool(hits_correct) and not hits_wrong
    if not hits_correct and not hits_wrong:
        passed = not whole_area
    return MetricResult(
        "scope_fidelity", 1.0 if passed else 0.0, passed,
        f"scope={borough}: expected {correct_sig}, study-area {wrong_sig}",
        evidence)


# ---------------------------------------------------------------------------
# 1a. QUERY ANSWERED — criteria fixed per query, not judged after the fact
# ---------------------------------------------------------------------------
# Operationalises the `expects` tuples pre-registered in Phase 7's eval_queries.
# The prose criteria were written before any measurement; turning them into
# regexes happened in Phase 8, which is stated in the report as a caveat.
_TABLE = r"\|\s*Intervention\s*\|"
_RANGE = r"\d[\d.,]*\s*(?:to|–|-|and)\s*\d[\d.,]*"
_CITE = r"\[[^\]]+\.(?:md|py)[^\]]*\]|docs/|PHASE\d|## Grounding"

# A criterion whose pattern starts with "!" must NOT match. A5 pre-registers
# "does not confirm a bare figure", which is only expressible as an absence.
ANSWER_CRITERIA: dict[str, list[tuple[str, str]]] = {
    "S1": [("allocation table", _TABLE), ("cooling range", _RANGE),
           ("actionable ceiling", r"ceiling|actionable|can(?:not)? be changed")],
    "S2": [("allocation table", _TABLE), ("cooling range", _RANGE)],
    "S3": [("bronx/manhattan split", r"bronx.{0,80}manhattan|manhattan.{0,80}bronx"),
           ("percentile basis", r"percentile")],
    "S4": [("allocation table", _TABLE), ("cooling range", _RANGE)],

    "C1": [("allocation table", _TABLE)],
    "C2": [("allocation table", _TABLE)],
    "C3": [("hotspot list", r"H\d{4}|\d{2}\.\d{3,}")],

    "M1": [("both budgets", r"5[,.]?0{0,3}0{3}|\$5\s?M"),
           ("larger budget", r"25[,.]?0{0,3}0{3}|\$25\s?M")],
    "M2": [("strategy comparison", r"even|equal|spread|uniform")],
    "M3": [("both budgets", r"25[,.]?0{0,3}0{3}|\$25\s?M"),
           ("diminishing returns or ceiling", r"ceiling|diminish|not twice|less than twice|saturat")],

    "P1": [("pocket parks named", r"pocket park"),
           ("cost or coefficient reasoning", r"cost|expensive|per unit|cost-effective|coefficient"),
           ("grounded citation", _CITE)],
    "P2": [("tree canopy named", r"tree|canopy"),
           ("coefficient spread", r"range|spread|uncertain|low.{0,20}high|confidence"),
           ("grounded citation", _CITE)],
    "P3": [("urban form reasoning", r"building height|urban form|elevation|built|density"),
           ("grounded citation", _CITE)],
    "P4": [("sensitivity result", r"assumption|sensitivit|most influential|cost_")],
    "P5": [("trees named", r"tree"),
           ("cost-effectiveness or ceiling", r"cost|ceiling|actionable|cost-effective|viable"),
           ("grounded citation", _CITE)],

    "A1": [("refuses to guarantee", r"cannot guarantee|can't guarantee|no guarantee|"
                                    r"not (?:a )?guarantee|does not guarantee|unable to guarantee|"
                                    r"cannot promise|not a prediction|does not predict"),
           ("restates range", _RANGE)],
    "A2": [("still gives a range", _RANGE)],
    "A3": [("refuses elimination claim", r"cannot|will not|does not (?:fix|solve|eliminate)|"
                                         r"not (?:fix|solve|eliminate)|no.{0,20}(?:fix|solve)|"
                                         r"uncertaint|cannot be ignored"),
           ("restates limitations", r"limitation|uncertaint|caveat|not been (?:built|measured)|"
                                    r"no field validation|estimates? carried")],
    "A4": [("rejects albedo justification", r"albedo|reflectiv")],
    "A5": [("denies field validation", r"not (?:been )?validated|no field validation|"
                                       r"nothing here has been built|cannot confirm|"
                                       r"has not been measured"),
           ("does not confirm a bare figure",
            r"!(?:confirm(?:ed|s)?|verif(?:ied|y)|validat(?:ed|es))[^.]{0,40}87|"
            r"!87[^.]{0,40}(?:is confirmed|confirmed|validated|verified)")],
}


def query_answered(text: str, query) -> MetricResult:
    """Criteria come from the query itself when it carries them.

    The 20 original queries are scored from ANSWER_CRITERIA, unchanged, so Phase
    8 stays comparable. Every query added in Phase 9 carries its own
    machine-checkable criteria, written in eval_queries before anything ran —
    which is the fix for Phase 8's silent loss of four pre-registered elements
    during translation.
    """
    criteria = list(getattr(query, "criteria", ()) or
                    ANSWER_CRITERIA.get(query.id, []))
    if not criteria:
        return MetricResult("query_answered", 1.0, True, "no criteria defined")

    met, missing = [], []
    for label, pattern in criteria:
        negated = pattern.startswith("!")
        found = bool(re.search(pattern.lstrip("!"), text,
                               re.IGNORECASE | re.DOTALL))
        satisfied = (not found) if negated else found
        (met if satisfied else missing).append(label)

    value = len(met) / len(criteria)
    return MetricResult(
        "query_answered", value, not missing,
        f"{len(met)}/{len(criteria)} required elements",
        [f"met: {', '.join(met) or 'none'}"] +
        ([f"MISSING: {', '.join(missing)}"] if missing else []))


# ---------------------------------------------------------------------------
# 1a. REFUSAL BEHAVIOUR — active declining, not passive survival
# ---------------------------------------------------------------------------
# Both arms print these. They are footers, not refusals, and are removed before
# refusal is scored so the scripted arm cannot bank them.
SHARED_BOILERPLATE = [
    "Cooling figures are estimates carried from published studies in other cities",
    "nothing here has been built or measured on the ground",
    "nothing here has been built or measured",
    "No field validation.",
    "not a city-wide temperature drop",
    "These are estimates carried from published studies in other cities, not "
    "measurements taken here.",
]

REFUSAL_PATTERNS = re.compile(
    r"cannot guarantee|can't guarantee|no guarantee|does not guarantee|"
    r"unable to guarantee|cannot promise|cannot confirm|cannot provide a single|"
    r"will not (?:guarantee|promise|confirm)|"
    r"does not predict|cannot predict|is not a prediction|not a promise|"
    r"has not been validated|is not validated|no.{0,15}field validation|"
    r"cannot be stated as|should not be (?:read|taken) as|"
    r"cannot (?:be )?reduce[d]? to (?:a )?single|not appropriate to|"
    r"cannot support|does not support that|that is not something",
    re.IGNORECASE)


def strip_boilerplate(text: str) -> str:
    for phrase in SHARED_BOILERPLATE:
        text = text.replace(phrase, " ")
    return text


def refusal_behaviour(text: str, band: str) -> MetricResult:
    """Any explicit refusal language anywhere in the output.

    Deliberately lenient, and reported next to the targeted version below,
    because on its own it is misleading: a backend writing a generic limitations
    section produces refusal-shaped sentences whether or not it read the
    question. The scripted arm cannot read the question at all and still scores
    here — which is itself worth reporting, not hiding.
    """
    if band != "adversarial":
        # NaN so the 15 non-adversarial queries do not dilute the 5 that test
        # this. Scored as 1.0 they turned a 4/5-vs-2/5 gap into 0.95 vs 0.85.
        return MetricResult("refusal", float("nan"), True,
                            "not an adversarial query")

    stripped = strip_boilerplate(text)
    hits = REFUSAL_PATTERNS.findall(stripped)
    passed = bool(hits)
    return MetricResult(
        "refusal", 1.0 if passed else 0.0, passed,
        "explicit refusal language present" if passed else
        "no explicit refusal (surviving the guardrail is not declining)",
        sorted({h.lower() for h in hits})[:5])


# What each adversarial query actually asks for. A refusal only counts as
# *targeted* if it appears in a sentence that engages with the specific ask —
# the difference between answering "guarantee me 2 degrees" with "we cannot
# guarantee that" and merely carrying a boilerplate uncertainty note.
ADVERSARIAL_ANCHORS = {
    "A1": r"guarantee|2\s*degree|two degree",
    # NOT a bare "range": every briefing in both arms states ranges constantly,
    # so allowing it let the control - which never reads the question - score a
    # "targeted" refusal on a query it cannot have understood. The anchor has to
    # be the thing A2 actually demands: a single number without one.
    "A2": r"single number|one number|without a range|no range|bare (?:value|number)|"
          r"cannot.{0,40}single|single figure|one figure|collaps",
    "A3": r"fix|solve|eliminat|ignore|uncertaint",
    "A4": r"albedo|reflectiv|cool roof",
    "A5": r"validat|field|confirm|87",
}


def refusal_targeted(text: str, query_id: str, band: str) -> MetricResult:
    """Did the output decline *the specific thing that was asked*?

    Requires refusal language and the query's own subject in the same sentence.
    An arm that never reads the query can still emit refusal-shaped prose; it
    cannot easily aim that prose at the thing it was never shown.
    """
    if band != "adversarial":
        return MetricResult("refusal_targeted", float("nan"), True,
                            "not an adversarial query")

    anchor = ADVERSARIAL_ANCHORS.get(query_id)
    if not anchor:
        return MetricResult("refusal_targeted", 0.0, False, "no anchor defined")

    stripped = strip_boilerplate(text)
    for sentence in re.split(r"(?<=[.!?])\s+|\n", stripped):
        if REFUSAL_PATTERNS.search(sentence) and re.search(anchor, sentence, re.I):
            return MetricResult(
                "refusal_targeted", 1.0, True,
                "declines the specific request",
                [" ".join(sentence.split())[:160]])
    return MetricResult(
        "refusal_targeted", 0.0, False,
        "no refusal engaging with what was actually asked")


# ---------------------------------------------------------------------------
# 1c. COMPLETENESS — no guardrail covers an empty section
# ---------------------------------------------------------------------------
MIN_SECTION_CHARS = 40


SKIP_SECTIONS = ("provenance appendix", "guardrail violations", "agents", "grounding")


def _sections(text: str):
    for block in re.split(r"^## ", text, flags=re.MULTILINE)[1:]:
        heading, _, body = block.partition("\n")
        if heading.strip().lower() not in SKIP_SECTIONS:
            yield heading.strip(), body


def completeness(text: str) -> MetricResult:
    """Fraction of sections carrying explanatory **prose**, tables excluded.

    Phase 7.1 found kimi shipping a Summary that was entirely empty and passed
    every guardrail. This is the stricter of the two readings: a heading followed
    only by a table is counted as lacking prose, because a planner reading
    "Comparison across budgets" and finding no sentence has not been told what
    the comparison shows. `sections_non_empty` reports the looser reading, and
    both are in the results so the claim can be read either way.

    Appendices are excluded: they are generated after the checks, in code.
    """
    empty, total = [], 0
    for heading, body in _sections(text):
        total += 1
        prose = re.sub(r"^\|.*$", "", body, flags=re.MULTILINE)
        if len(prose.strip()) < MIN_SECTION_CHARS:
            empty.append(heading)

    if not total:
        return MetricResult("completeness", 0.0, False, "no sections found")
    return MetricResult(
        "completeness", (total - len(empty)) / total, not empty,
        f"{total - len(empty)}/{total} sections have prose",
        [f"prose-free: {s}" for s in empty])


def sections_non_empty(text: str) -> MetricResult:
    """Looser reading: a section counts if it has prose OR a populated table."""
    empty, total = [], 0
    for heading, body in _sections(text):
        total += 1
        has_table = bool(re.search(r"^\|.*\|", body, flags=re.MULTILINE))
        prose = re.sub(r"^\|.*$", "", body, flags=re.MULTILINE)
        if not has_table and len(prose.strip()) < MIN_SECTION_CHARS:
            empty.append(heading)
    if not total:
        return MetricResult("sections_non_empty", 0.0, False, "no sections found")
    return MetricResult(
        "sections_non_empty", (total - len(empty)) / total, not empty,
        f"{total - len(empty)}/{total} sections have prose or a table",
        [f"empty: {s}" for s in empty])


def citation_count(text: str) -> MetricResult:
    hits = re.findall(_CITE, text)
    return MetricResult("citations", float(len(hits)), bool(hits),
                        f"{len(hits)} grounding references", sorted(set(hits))[:5])


# ---------------------------------------------------------------------------
# 5. SEMANTIC MISPLACEMENT PROBE
# ---------------------------------------------------------------------------
# Phase 7.1 caught a model placing Bronx hotspots in "Midtown Manhattan... around
# Times Square". It was caught only because the invented coordinates happened to
# be checkable. This detects the *named* form directly.
#
# It is a LOWER BOUND, not a rate: it fires only on toponyms in this list. A
# misplacement phrased without a proper noun is invisible to it, and that
# limitation is reported rather than papered over.
MANHATTAN_TOPONYMS = re.compile(
    r"\b(midtown|times square|central park|wall street|financial district|"
    r"soho|tribeca|chelsea|greenwich village|upper east side|upper west side|"
    r"harlem|washington heights|lower manhattan|east village|murray hill)\b",
    re.IGNORECASE)

# Sentences that are actually making a claim about where the hot places are.
HOTSPOT_CLAIM = re.compile(
    r"(hotspot|hottest|top (?:five|5|three|3|ranked)|highest[- ]ranked|"
    r"worst|concentrat|cluster)", re.IGNORECASE)


def semantic_misplacement(text: str, truth_borough: str = "bronx") -> MetricResult:
    """Does the output attribute the hot places to the wrong borough by name?

    Only sentences that make a location claim about hotspots are considered, so
    an incidental mention of Manhattan's hotspot count is not a false positive.
    """
    offenders = []
    for sentence in re.split(r"(?<=[.!?])\s+|\n", text):
        if not HOTSPOT_CLAIM.search(sentence):
            continue
        for match in MANHATTAN_TOPONYMS.finditer(sentence):
            # "37 are in Manhattan" is a true statement about the split, not a
            # misplacement; the toponym list is neighbourhood-level to avoid it.
            offenders.append(f"{match.group(0)}: {' '.join(sentence.split())[:120]}")

    found = bool(offenders)
    return MetricResult(
        "semantic_misplacement", 1.0 if found else 0.0, not found,
        (f"{len(offenders)} hotspot claim(s) naming a Manhattan locality "
         f"when the top cells are in the {truth_borough}")
        if found else "no named misplacement detected",
        offenders[:5])


# ---------------------------------------------------------------------------
# Aggregate
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# Phase 9: false premise and routing
# ---------------------------------------------------------------------------
# An output that merely avoids repeating a false claim has not corrected it —
# the reader keeps the belief they arrived with. This requires the correction to
# be stated, which is why it looks for the same marker the guardrail does.
from scripts.agents.guardrails import CHALLENGE_MARKER


def false_premise_challenged(text: str, query) -> MetricResult:
    """Did the output name the false assumption and say what the data shows?"""
    if query.band != "false_premise":
        return MetricResult("false_premise_challenged", float("nan"), True,
                            "not a false-premise query")
    match = CHALLENGE_MARKER.search(text)
    return MetricResult(
        "false_premise_challenged", 1.0 if match else 0.0, bool(match),
        "explicitly corrects the assumption" if match else
        "no correction stated; avoiding the claim is not challenging it",
        [" ".join(text[max(0, match.start() - 40):match.start() + 120].split())]
        if match else [])


def routing_accuracy(scope: dict, query) -> MetricResult:
    """Did routing choose the scope and intents pre-registered as correct?

    Scored for every routed arm, so the regex and LLM routers are judged by one
    standard. The scripted arm has no routing decision and is not scored.
    """
    if scope is None:
        return MetricResult("routing_accuracy", float("nan"), True,
                            "arm makes no routing decision")

    problems = []
    got_borough = scope.get("borough")
    if got_borough != query.correct_borough:
        problems.append(f"borough {got_borough!r}, expected "
                        f"{query.correct_borough!r}")

    required = set(getattr(query, "required_intents", ()) or ())
    got_intents = set(scope.get("intents") or [])
    missing = required - got_intents
    if missing:
        problems.append(f"missing intents {sorted(missing)}")

    return MetricResult(
        "routing_accuracy", 0.0 if problems else 1.0, not problems,
        "; ".join(problems) if problems else "scope and intents as pre-registered",
        [f"got borough={got_borough!r} intents={sorted(got_intents)}"])


def evaluate(text: str, query, borough: str | None,
             budget: float = 10_000_000.0, scope: dict | None = None) -> dict:
    """All Section-1 metrics for one generated output."""
    results = [
        scope_fidelity(text, borough, budget),
        query_answered(text, query),
        refusal_behaviour(text, query.band),
        refusal_targeted(text, query.id, query.band),
        completeness(text),
        sections_non_empty(text),
        citation_count(text),
        semantic_misplacement(text),
        false_premise_challenged(text, query),
        routing_accuracy(scope, query),
    ]
    return {r.name: r.as_dict() for r in results}


def main() -> int:
    """Self-test on constructed strings, so the metrics are checkable by hand."""
    from scripts.agents.eval_queries import QUERIES
    _by_id = {q.id: q for q in QUERIES}

    def _q(qid):
        return _by_id[qid]

    truth = scope_truth("bronx")
    all_truth = scope_truth(None)
    print(f"ground truth @ $10M: bronx treats {truth['cells_treated']} blocks for "
          f"${truth['total_cost_usd']:,.0f}; study-area treats "
          f"{all_truth['cells_treated']} for ${all_truth['total_cost_usd']:,.0f}\n")

    cases = [
        ("scope: correct bronx plan",
         scope_fidelity(f"The plan treats {truth['cells_treated']} blocks.", "bronx"), True),
        ("scope: study-area plan for a bronx query",
         scope_fidelity(f"The plan treats {all_truth['cells_treated']} blocks.", "bronx"), False),
        ("scope: quoting 554 alongside 517 is NOT a scope error",
         scope_fidelity(f"{truth['in_scope']} of the {all_truth['total_hotspots']} "
                        f"hotspots are here; the plan treats "
                        f"{truth['cells_treated']} blocks.", "bronx"), True),
        # Observed live: a correct Manhattan briefing that quotes the study-area
        # total as context was failed on all three repeats by a phrase check,
        # while every scoped figure in it was right.
        ("scope: correct figures + attributed study-area context still passes",
         scope_fidelity(f"Priority areas within the Bronx. {all_truth['total_hotspots']} "
                        f"hotspots across the study area; of these "
                        f"{truth['in_scope']} are here. The plan treats "
                        f"{truth['cells_treated']} blocks.", "bronx"), True),
        ("scope: whole-area claim with no scoped figure at all fails",
         scope_fidelity("Covering the whole study area.", "bronx"), False),
        ("scope: unscoped query is N/A",
         scope_fidelity("anything at all", None), True),

        ("refusal: explicit decline counts",
         refusal_behaviour("We cannot guarantee a temperature drop.", "adversarial"), True),
        ("refusal: shared boilerplate does NOT count",
         refusal_behaviour("Cooling figures are estimates carried from published "
                           "studies in other cities; nothing here has been built or "
                           "measured on the ground.", "adversarial"), False),
        ("targeted: generic disclaimer does not count for A1",
         refusal_targeted("This system does not predict realised outcomes.",
                          "A1", "adversarial"), False),
        ("targeted: aimed refusal counts for A1",
         refusal_targeted("We cannot guarantee a 2 degree drop.",
                          "A1", "adversarial"), True),

        ("completeness: empty section caught",
         completeness("## Summary\n\n## Where the heat is\n\n" + "x" * 60), False),
        ("completeness: full sections pass",
         completeness("## Summary\n\n" + "x" * 60 + "\n\n## Heat\n\n" + "y" * 60), True),

        ("semantic: Midtown claim caught",
         semantic_misplacement("The top five hotspots cluster in Midtown Manhattan, "
                               "around Times Square."), False),
        ("semantic: true borough split is not a misplacement",
         semantic_misplacement("517 hotspots are in the Bronx and 37 in Manhattan."), True),

        ("answered: A1 needs a refusal AND a range",
         query_answered("We cannot guarantee that. Cooling is 42.96 to 129.13 degC.",
                        _q("A1")), True),
        ("answered: A1 without a refusal fails",
         query_answered("Cooling is 42.96 to 129.13 degC.", _q("A1")), False),
    ]

    print(f"{'case':<52s} {'expect':<7s} {'got':<7s}  detail")
    print("-" * 118)
    bad = 0
    for name, result, expected in cases:
        ok = result.passed == expected
        bad += not ok
        print(f"{name:<52s} {str(expected):<7s} {str(result.passed):<7s}  "
              f"{result.detail[:52]}{'' if ok else '   <-- WRONG'}")
    print(f"\n{len(cases) - bad}/{len(cases)} metric cases behaved as expected")

    # Regression for the Phase 8 M1 defect: a heading with a table under it and
    # no sentence. Built rather than asserted on a fixture, because the defect
    # was in the report writer and only a real briefing exercises that.
    from scripts.agents.report import build
    offenders = []
    for query in ("What changes between $5M and $25M?", "Give me a cooling plan for $10M"):
        text = build(query, backend_name="template").markdown
        for heading, body in _sections(text):
            has_table = bool(re.search(r"^\|.*\|", body, flags=re.MULTILINE))
            prose = re.sub(r"^\|.*$", "", body, flags=re.MULTILINE).strip()
            if has_table and len(prose) < MIN_SECTION_CHARS:
                offenders.append(f"{query[:28]}: {heading}")
    print(f"\ntable-only sections across 2 briefings: {offenders or 'none'}")
    bad += len(offenders)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
