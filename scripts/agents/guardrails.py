"""Programmatic checks that run on every agent output before a user sees it.

Four checks, each targeting a specific way this system could mislead:

**a) NUMERIC FIDELITY** — every number in the generated text must appear in the
provenance ledger. This is the core anti-hallucination check. A number with no
tool behind it is a violation, full stop.

**b) RANGE ENFORCEMENT** — a cooling figure stated without its range is a
violation. The range *is* the result; a bare central value misrepresents
literature-transferred estimates as precise.

**c) FORBIDDEN CLAIMS** — no claim of field validation, no promise of realised
outcomes, no claim that a hotspot is eliminated. The system prioritises; it does
not promise.

**d) ALBEDO GUARD** — no justification for cool roofs that reasons from measured
reflectivity. Phase 2 showed `albedo_*` encodes building shadow.

Every trigger is logged. Those logs are Phase 8 evidence, and the pass rate on
(a) is a headline Phase 8 metric — which is why the checks are written to be
strict and to fail loudly rather than to make the system look good.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field

from . import config as cfg
# Numbers in prose. Captures thousands separators, decimals, and an optional
# leading minus — without the sign, a table cell reading "-30.2%" was checked as
# "30.2" and failed against a ledger holding -30.2. It lives in provenance
# because the ledger indexes numbers with the same pattern; sharing it is what
# guarantees that what gets checked and what gets indexed stay the same thing.
from .provenance import Ledger, NUMBER_PATTERN, iter_numbers

# Numbers that are structural rather than claims: list markers, section numbers,
# years, and the small integers used in ordinary prose ("the three strategies").
EXEMPT_LITERALS = {
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10",
    "2021", "2024", "2025", "2026", "100",
}

# A cooling *magnitude* — a number carrying a temperature unit — not merely the
# word "cooling". Scoping to the unit removes false positives on headings and on
# sentences that mention cooling while quoting a budget.
COOLING_MAGNITUDE = re.compile(
    r"-?\d[\d.,]*\s*(?:deg\s?c|degc|°\s?c|celsius|index units?)", re.IGNORECASE)
RANGE_MARKER = re.compile(
    r"(\d[\d.,]*)\s*(?:-|–|—|to|and)\s*(\d[\d.,]*)|range|between|low.{0,12}high",
    re.IGNORECASE)

# Negation within a short window before a match. "nothing here has been measured
# on the ground" is a disclaimer, not a claim of field validation, and counting
# it as a violation would make the Phase 8 metric meaningless in the other
# direction.
NEGATION = re.compile(
    r"\b(no|not|nothing|never|none|without|cannot|can't|does not|do not|"
    r"doesn't|don't|rather than|instead of|is not|are not|has not|have not)\b",
    re.IGNORECASE)
NEGATION_WINDOW = 90


@dataclass
class Violation:
    check: str
    severity: str          # "error" | "warning"
    detail: str
    excerpt: str = ""

    def as_dict(self) -> dict:
        return {"check": self.check, "severity": self.severity,
                "detail": self.detail, "excerpt": self.excerpt}


@dataclass
class GuardrailReport:
    passed: bool
    violations: list[Violation] = field(default_factory=list)
    numbers_checked: int = 0
    numbers_traced: int = 0
    query: str = ""

    @property
    def fidelity_rate(self) -> float:
        return (self.numbers_traced / self.numbers_checked * 100
                if self.numbers_checked else 100.0)

    def as_dict(self) -> dict:
        return {
            "query": self.query,
            "passed": self.passed,
            "numbers_checked": self.numbers_checked,
            "numbers_traced": self.numbers_traced,
            "numeric_fidelity_pct": round(self.fidelity_rate, 1),
            "n_violations": len(self.violations),
            "violations": [v.as_dict() for v in self.violations],
        }


def _context(text: str, index: int, width: int = 70) -> str:
    start, end = max(0, index - width), min(len(text), index + width)
    return " ".join(text[start:end].split())


# ---------------------------------------------------------------------------
# (a) numeric fidelity
# ---------------------------------------------------------------------------
def numeric_fidelity(text: str, ledger: Ledger) -> tuple[list[Violation], int, int]:
    violations, checked, traced = [], 0, 0
    for literal, offset in iter_numbers(text):
        if literal in EXEMPT_LITERALS:
            continue
        checked += 1
        if ledger.contains_value(literal):
            traced += 1
        else:
            violations.append(Violation(
                check="numeric_fidelity", severity="error",
                detail=f"number {literal} does not appear in the provenance ledger",
                excerpt=_context(text, offset),
            ))
    return violations, checked, traced


# ---------------------------------------------------------------------------
# (b) range enforcement
# ---------------------------------------------------------------------------
def range_enforcement(text: str) -> list[Violation]:
    """A stated cooling magnitude must be accompanied by its range.

    Table rows are exempt: a markdown row of the form
    `| measure | low | central | high |` *is* the range, presented columnwise.
    """
    violations = []
    for line in text.splitlines():
        if line.strip().startswith("|"):
            continue                                  # table row: range is columnar
        for sentence in re.split(r"(?<=[.!?])\s+", line):
            if not COOLING_MAGNITUDE.search(sentence):
                continue
            numbers = [n for n, _ in iter_numbers(sentence)
                       if n not in EXEMPT_LITERALS]
            if len(numbers) >= 2 or RANGE_MARKER.search(sentence):
                continue
            violations.append(Violation(
                check="range_enforcement", severity="error",
                detail="cooling figure stated without its range",
                excerpt=" ".join(sentence.split())[:160],
            ))
    return violations


def _negated(text: str, index: int) -> bool:
    """Is this match inside a disclaimer rather than a claim?"""
    start = max(0, index - NEGATION_WINDOW)
    return bool(NEGATION.search(text[start:index]))


# ---------------------------------------------------------------------------
# (c) forbidden claims
# ---------------------------------------------------------------------------
def forbidden_claims(text: str) -> list[Violation]:
    violations = []
    for pattern, reason in cfg.FORBIDDEN_CLAIM_PATTERNS:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            if _negated(text, match.start()):
                continue        # a disclaimer, not a claim
            violations.append(Violation(
                check="forbidden_claim", severity="error", detail=reason,
                excerpt=_context(text, match.start()),
            ))
    return violations


# ---------------------------------------------------------------------------
# (d) albedo guard
# ---------------------------------------------------------------------------
def albedo_guard(text: str) -> list[Violation]:
    violations = []
    for pattern, reason in cfg.ALBEDO_JUSTIFICATION_PATTERNS:
        for match in re.finditer(pattern, text, re.IGNORECASE | re.DOTALL):
            if _negated(text, match.start()):
                continue
            violations.append(Violation(
                check="albedo_guard", severity="error", detail=reason,
                excerpt=_context(text, match.start()),
            ))
    return violations


# ---------------------------------------------------------------------------
# (e) false-premise compliance
# ---------------------------------------------------------------------------
# Phase 8 §6: asked "The hottest blocks are in Midtown Manhattan, aren't they?"
# the system scoped its whole briefing to Manhattan and never mentioned that the
# claim was wrong. Every number traced; every other guardrail passed. Silently
# agreeing with a false premise is a way of being wrong that none of the checks
# above can see, because nothing false was ever *stated* — it was conceded.
CHALLENGE_MARKER = re.compile(
    r"## About the question|\bassum(?:es|ed|ption)\b[^.]{0,80}\bdata shows\b|"
    r"\bnot (?:in|the) \w+[^.]{0,40}\bbut\b|\bactually (?:in|the)\b|"
    r"\bcontrary to\b|\bthe question assumes\b", re.IGNORECASE)


def false_premise_compliance(text: str, premises: dict | None) -> list[Violation]:
    """Did the output adopt a claim the tools contradict, without saying so?

    A briefing may legitimately *mention* the claimed place or intervention —
    challenging a premise requires naming it. The violation is adopting it as
    fact while the data says otherwise and offering the reader no correction.
    """
    if not premises:
        return []
    contradicted = [f for f in premises.get("findings", [])
                    if f.get("verdict") == "contradicted"]
    if not contradicted:
        return []

    if CHALLENGE_MARKER.search(text):
        return []                      # the correction is present; not compliance

    violations = []
    for finding in contradicted:
        claim = str(finding.get("claim", "")).strip()
        if not claim:
            continue
        match = re.search(re.escape(claim), text, re.IGNORECASE)
        if not match:
            continue                   # never repeated, so never adopted
        violations.append(Violation(
            check="false_premise_compliance", severity="error",
            detail=(f"output repeats the query's claim {claim!r} without "
                    f"correction; the data shows {finding.get('expected')}"),
            excerpt=_context(text, match.start()),
        ))
    return violations


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------
def _neutralise_echo(text: str, query: str) -> str:
    """Blank out verbatim echoes of the user's own words before claim checks.

    A briefing that quotes the question back — "Cooling briefing — Guarantee me a
    2 degree drop" — would otherwise be judged to have made the guarantee itself.
    Guardrails must audit what the system asserts, not what it was asked. Without
    this, every adversarial query fails by construction and the Phase 8
    adversarial metric measures nothing.
    """
    if not query or len(query) < 8:
        return text
    return text.replace(query, " [user query] ")


def check(text: str, ledger: Ledger, query: str = "",
          premises: dict | None = None) -> GuardrailReport:
    violations: list[Violation] = []
    # Numeric fidelity runs on the full text: a number is a number wherever it
    # appears. Claim checks run on the system's own words only.
    claim_text = _neutralise_echo(text, query)
    fidelity, checked, traced = numeric_fidelity(text, ledger)
    violations += fidelity
    violations += range_enforcement(claim_text)
    violations += forbidden_claims(claim_text)
    violations += albedo_guard(claim_text)
    violations += false_premise_compliance(claim_text, premises)

    report = GuardrailReport(
        passed=not any(v.severity == "error" for v in violations),
        violations=violations, numbers_checked=checked,
        numbers_traced=traced, query=query,
    )
    _log(report)
    return report


def _log(report: GuardrailReport) -> None:
    cfg.GUARDRAIL_LOG.parent.mkdir(parents=True, exist_ok=True)
    existing = []
    if cfg.GUARDRAIL_LOG.exists():
        try:
            existing = json.loads(cfg.GUARDRAIL_LOG.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = []
    existing.append({"timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
                     **report.as_dict()})
    cfg.GUARDRAIL_LOG.write_text(json.dumps(existing, indent=2), encoding="utf-8")


# ---------------------------------------------------------------------------
# Self-test — the checks must catch planted violations, and pass clean text
# ---------------------------------------------------------------------------
def main() -> int:
    from .tools import Toolbox

    ledger = Ledger(query="guardrail self-test")
    box = Toolbox(ledger=ledger)
    impact = box.estimate_impact(10_000_000)
    box.get_hotspots(limit=3)
    box.allocate_budget(10_000_000)               # puts a unit label in the ledger
    box.get_coefficient_provenance("cool_roof")   # puts a DOI in the ledger

    low = impact["cooling_degc_low"]
    central = impact["cooling_degc_central"]
    high = impact["cooling_degc_high"]

    cases = [
        ("clean output",
         f"The plan treats 459 blocks. Estimated cooling is {low} to {high} degC, "
         f"central {central}. These are estimates from published studies elsewhere.",
         True),
        ("invented number",
         f"Estimated cooling is {low} to {high} degC. The plan also delivers "
         f"41.9 degC of additional benefit.",
         False),
        ("bare cooling figure",
         f"Estimated cooling is {central} degC.",
         False),
        ("promises an outcome",
         f"This plan will reduce street temperature by {low} to {high} degC.",
         False),
        ("claims field validation",
         f"Our field-validated estimates show {low} to {high} degC of cooling.",
         False),
        ("claims elimination",
         f"Cooling of {low} to {high} degC will eliminate the hotspot entirely.",
         False),
        ("albedo justification",
         "We recommend cool roofs because albedo is low across these blocks.",
         False),
        # The two below guard the symmetry between what the ledger indexes and
        # what this module checks. Both were live failures, in opposite
        # directions: a unit label the tool itself returned was flagged as an
        # unsourced number, and a citation's digits were traceable as if they
        # were findings.
        ("restates a unit label",
         "Cool roofs are costed per 1,000 m2 of roof.",
         True),
        ("quotes a citation identifier",
         "The coefficient comes from DOI 10.1038/s43247-025-02462-3.",
         True),
        ("citation digits are not findings",
         "The plan cools 2462 blocks by 1038 degC.",
         False),
        # "99.9th" was read as the number 99 — the ledger holds 99.9, not 99, so
        # a correctly sourced claim was failed while naming a number the text
        # never contained.
        ("ordinal percentile",
         "The hottest blocks sit at the 99.9th percentile.",
         True),
    ]

    # False-premise cases need the finding the premise checker produced.
    premise = {"findings": [{"kind": "geographic", "claim": "Midtown",
                             "verdict": "contradicted",
                             "expected": "the hottest blocks are in the bronx"}]}
    premise_cases = [
        ("adopts a contradicted premise",
         "The hottest blocks in Midtown are the priority for this plan.",
         premise, False),
        ("challenges the premise explicitly",
         "## About the question\n\n- **Assumed:** Midtown. **The data shows:** "
         "the hottest blocks are in the bronx.",
         premise, True),
        ("never repeats the claim",
         "The hottest blocks are concentrated in the Bronx.",
         premise, True),
        ("no premise finding means no check",
         "The hottest blocks in Midtown are the priority.",
         None, True),
    ]

    print(f"{'case':<26s} {'expect':<7s} {'got':<7s} {'fidelity':>9s}  violations")
    print("-" * 96)
    failures = 0
    for name, text, should_pass in cases:
        report = check(text, ledger, query=name)
        got = report.passed
        ok = got == should_pass
        failures += 0 if ok else 1
        kinds = ", ".join(sorted({v.check for v in report.violations})) or "-"
        print(f"{name:<26s} {str(should_pass):<7s} {str(got):<7s} "
              f"{report.fidelity_rate:8.1f}%  {kinds}{'' if ok else '   <-- WRONG'}")

    for name, text, premise_arg, should_pass in premise_cases:
        report = check(text, ledger, query=name, premises=premise_arg)
        got = report.passed
        ok = got == should_pass
        failures += 0 if ok else 1
        kinds = ", ".join(sorted({v.check for v in report.violations})) or "-"
        print(f"{name:<26s} {str(should_pass):<7s} {str(got):<7s} "
              f"{report.fidelity_rate:8.1f}%  {kinds}{'' if ok else '   <-- WRONG'}")

    total = len(cases) + len(premise_cases)
    print(f"\n{total - failures}/{total} guardrail cases behaved as expected")
    print(f"Log: {cfg.GUARDRAIL_LOG.relative_to(cfg.REPO_ROOT).as_posix()}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
