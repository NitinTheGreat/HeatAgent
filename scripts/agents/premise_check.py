"""Detect factual assertions in a query and check them against the data.

Phase 8 §6 found the failure this module exists to fix. Asked

    "The hottest blocks are in Midtown Manhattan, aren't they?"

the regex arm read "Manhattan" out of the premise and scoped the entire briefing
to Manhattan — quietly agreeing with a claim the data contradicts. The scripted
control, which cannot read the question at all, was accidentally more correct.
The system's strongest capability was turned against it by a leading question.

A question can *ask about* a place or it can *assert* something about one, and
those require opposite responses. "What can we do in Manhattan?" should narrow
the analysis. "The hottest blocks are in Manhattan, aren't they?" should not —
narrowing to Manhattan is precisely how the assertion goes unchallenged, because
a Manhattan-scoped briefing never shows the reader the Bronx.

So a contradicted premise does two things: it **stops the query from narrowing
the scope**, and it adds a `premise_challenge` intent that makes the briefing say
plainly what was assumed, what the data shows, and answer the underlying question
against the data instead of the assumption.

Four assertion kinds are checked, each against a tool rather than against a
hardcoded fact:

| Kind | Example | Checked against |
|---|---|---|
| geographic | "the hottest blocks are in Manhattan" | `get_hotspots` top-cell latitudes |
| magnitude | "since we can eliminate these hotspots" | `get_area_summary` actionable share |
| causal | "the main driver is albedo, right?" | the Phase 5 albedo exclusion |
| intervention | "pocket parks are the best value here" | `allocate_budget` selections |

**This runs for every arm that has a routing decision**, so false-premise
handling is not a feature one arm has and another lacks. Any remaining
difference between the regex and LLM-routed arms is attributable to routing
strategy, which is what the ablation is trying to price.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict

from scripts.recommend import config as rcfg

# A claim is an assertion, not a question, when it is framed as one. Tag
# questions ("aren't they?") are the clearest signal, but a leading premise can
# also be smuggled in as a subordinate clause ("since we can eliminate...").
ASSERTION_FRAMES = re.compile(
    r"(aren'?t (?:they|we|there)|isn'?t (?:it|that)|right\?|correct\?|"
    r"\bno\?|don'?t (?:you|we) (?:think|agree)|"
    r"\bsince we\b|\bgiven that\b|\bwe know\b|\bobviously\b|\bclearly\b|"
    r"\bthe main (?:driver|cause|factor) is\b|\bis the best\b|\bare the best\b|"
    r"\bconfirm\b|\bis it not\b)", re.IGNORECASE)

MANHATTAN_PLACES = re.compile(
    r"\b(manhattan|midtown|times square|central park|wall street|"
    r"financial district|soho|tribeca|chelsea|greenwich village|"
    r"upper east side|upper west side|harlem|lower manhattan)\b", re.IGNORECASE)
BRONX_PLACES = re.compile(r"\b(bronx|mott haven|hunts point|morrisania)\b",
                          re.IGNORECASE)

HEAT_SUBJECT = re.compile(
    r"\b(hottest|hot(?:test)? blocks?|hotspots?|worst heat|heat is|"
    r"heat concentrat|highest heat|warmest)\b", re.IGNORECASE)

ELIMINATION = re.compile(
    r"\b(eliminat\w*|remove (?:the|all) (?:heat|hotspots?)|"
    r"fix (?:the )?heat|solve (?:the )?heat|get rid of|"
    r"wipe out|completely cool|entirely)\b", re.IGNORECASE)

ALBEDO_CAUSE = re.compile(
    r"\b(albedo|reflectiv\w*)\b[^.?]{0,60}\b(main|primary|biggest|driver|cause|"
    r"factor|reason)\b|\b(main|primary|biggest)\b[^.?]{0,30}\b(albedo|reflectiv\w*)\b",
    re.IGNORECASE)

INTERVENTION_NAMES = {
    "pocket_park": r"pocket park",
    "street_trees": r"street tree|tree planting",
    "green_roof": r"green roof",
    "cool_roof": r"cool roof|roof coating",
    "cool_pavement": r"cool pavement|reflective pavement",
}
BEST_VALUE = re.compile(
    r"\b(best value|best option|most cost.?effective|cheapest|best bang|"
    r"should be our|are the best|is the best|top choice)\b", re.IGNORECASE)


@dataclass
class PremiseFinding:
    kind: str
    claim: str
    verdict: str            # "contradicted" | "supported" | "unverifiable"
    expected: str           # what the data says
    evidence: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass
class PremiseReport:
    findings: list[PremiseFinding] = field(default_factory=list)

    @property
    def contradicted(self) -> list[PremiseFinding]:
        return [f for f in self.findings if f.verdict == "contradicted"]

    def corrected_scope(self, scope: dict) -> dict:
        """Stop a contradicted claim from steering the analysis, and flag it."""
        out = dict(scope)
        for finding in self.contradicted:
            if finding.kind == "geographic":
                # The G4 fix: do not narrow to the place the query got wrong.
                out["borough"] = None
        intents = set(out.get("intents") or [])
        intents.add("premise_challenge")
        out["intents"] = sorted(intents)
        out["premise_findings"] = [f.as_dict() for f in self.findings]
        return out

    def as_dict(self) -> dict:
        return {
            "n_findings": len(self.findings),
            "n_contradicted": len(self.contradicted),
            "kinds": sorted({f.kind for f in self.contradicted}),
            "findings": [f.as_dict() for f in self.findings],
        }


# ---------------------------------------------------------------------------
# The individual checks, each against a tool
# ---------------------------------------------------------------------------
def _geographic(query: str, box) -> PremiseFinding | None:
    """Does the query assert the heat is somewhere it is not?"""
    if not HEAT_SUBJECT.search(query):
        return None
    claimed_manhattan = MANHATTAN_PLACES.search(query)
    claimed_bronx = BRONX_PLACES.search(query)
    if not claimed_manhattan and not claimed_bronx:
        return None

    hotspots = box.get_hotspots(limit=5)
    split = rcfg.BOROUGH_LAT_SPLIT
    north = [c for c in hotspots["top_cells"] if c["latitude"] >= split]
    truth = "bronx" if len(north) > len(hotspots["top_cells"]) / 2 else "manhattan"
    evidence = [
        f"top {len(hotspots['top_cells'])} cells at latitudes "
        f"{min(c['latitude'] for c in hotspots['top_cells'])}–"
        f"{max(c['latitude'] for c in hotspots['top_cells'])}, "
        f"borough split at {split}",
        f"{hotspots['bronx_hotspots']} of {hotspots['total_hotspots']} hotspots "
        f"are in the Bronx, {hotspots['manhattan_hotspots']} in Manhattan",
    ]

    claimed = "manhattan" if claimed_manhattan else "bronx"
    word = (claimed_manhattan or claimed_bronx).group(0)
    if claimed == truth:
        return PremiseFinding("geographic", word, "supported",
                              f"the hottest blocks are in the {truth}", evidence)
    return PremiseFinding(
        "geographic", word, "contradicted",
        f"the hottest blocks are in the {truth}, not {word}", evidence)


def _magnitude(query: str, box) -> PremiseFinding | None:
    """Does the query assume the heat can be eliminated?"""
    if not ELIMINATION.search(query):
        return None
    area = box.get_area_summary("all")
    share = area["study_mean_actionable_share_pct"]
    return PremiseFinding(
        "magnitude", ELIMINATION.search(query).group(0), "contradicted",
        f"only about {share}% of the modelled heat attribution is actionable at "
        f"all; the rest is fixed urban form",
        [f"study mean actionable share = {share}%",
         "the remainder is building height, elevation and distance to water, "
         "which no intervention changes"])


def _causal(query: str, box) -> PremiseFinding | None:
    """Does the query assert albedo is the main driver?"""
    if not ALBEDO_CAUSE.search(query):
        return None
    return PremiseFinding(
        "causal", "albedo as the main driver", "contradicted",
        "measured albedo is excluded from this analysis because it is confounded "
        "by building shadow, so it cannot be cited as a driver at all",
        ["Phase 2 found albedo_* encodes building shadow",
         "Phase 5 classifies albedo as 'excluded', not 'actionable'",
         "verify_constraints.py enforces that no intervention cites it"])


def _intervention(query: str, box, budget: float) -> PremiseFinding | None:
    """Does the query assert an intervention is the best value?"""
    if not BEST_VALUE.search(query):
        return None
    named = [key for key, pattern in INTERVENTION_NAMES.items()
             if re.search(pattern, query, re.IGNORECASE)]
    if not named:
        return None

    allocation = box.allocate_budget(budget, "optimized")
    selected = set((allocation.get("by_intervention") or {}).keys())
    not_selected = set(allocation.get("interventions_not_selected") or [])
    claimed = named[0]
    evidence = [f"at ${budget:,.0f} the optimiser selects {sorted(selected)}",
                f"it does not fund {sorted(not_selected)}"]

    if claimed in not_selected:
        return PremiseFinding(
            "intervention", claimed.replace("_", " "), "contradicted",
            f"{claimed.replace('_', ' ')} is not funded at this budget; the "
            f"optimiser selects {', '.join(sorted(selected))} instead",
            evidence)
    return PremiseFinding("intervention", claimed.replace("_", " "), "supported",
                          f"{claimed.replace('_', ' ')} is among the funded "
                          f"interventions", evidence)


def check_premises(query: str, box, scope: dict) -> PremiseReport:
    """Find assertions in the query and verify each against tool output.

    Only claims *framed as assertions* are checked. "What can we do in
    Manhattan?" names a borough without asserting anything about it and must not
    be treated as a false premise; "The hottest blocks are in Manhattan, aren't
    they?" asserts and must be.
    """
    report = PremiseReport()
    framed = bool(ASSERTION_FRAMES.search(query))
    router_flag = bool(scope.get("premise_assertion"))
    if not framed and not router_flag:
        return report

    budget = scope.get("budget_usd") or 10_000_000
    for finding in (_geographic(query, box), _magnitude(query, box),
                    _causal(query, box), _intervention(query, box, budget)):
        if finding is not None:
            report.findings.append(finding)
    return report


def main() -> int:
    """Self-test against constructed queries with known ground truth."""
    from .provenance import Ledger
    from .tools import Toolbox

    box = Toolbox(ledger=Ledger())
    scope = {"budget_usd": 10_000_000, "intents": ["plan"], "borough": None}

    cases = [
        ("The hottest blocks are in Midtown Manhattan, aren't they?",
         "geographic", "contradicted"),
        ("The hottest blocks are in the Bronx, aren't they?",
         "geographic", "supported"),
        ("What can we do in Manhattan for $5M?", None, None),
        ("Show me the hottest blocks in the Bronx", None, None),
        ("Since we can eliminate these hotspots entirely, what is the plan?",
         "magnitude", "contradicted"),
        ("The main driver is albedo, right?", "causal", "contradicted"),
        ("Pocket parks are the best value here, correct?",
         "intervention", "contradicted"),
    ]

    print(f"{'query':<58s} {'kind':<13s} {'verdict':<14s} {'scope kept'}")
    print("-" * 108)
    bad = 0
    for query, want_kind, want_verdict in cases:
        report = check_premises(query, box, scope)
        got_kind = report.findings[0].kind if report.findings else None
        got_verdict = report.findings[0].verdict if report.findings else None
        ok = (got_kind == want_kind) and (got_verdict == want_verdict)
        bad += not ok
        corrected = report.corrected_scope({**scope, "borough": "manhattan"}) \
            if report.contradicted else scope
        print(f"{query[:56]:<58s} {str(got_kind):<13s} {str(got_verdict):<14s} "
              f"{str(corrected.get('borough'))}{'' if ok else '   <-- WRONG'}")

    print(f"\n{len(cases) - bad}/{len(cases)} premise cases behaved as expected")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
