"""Verify the *claims* in a briefing, not just the numbers. Exploratory.

Phase 7.1 demonstrated that number-level grounding is not enough. A briefing
placed Bronx hotspots in "Midtown Manhattan... around Times Square" while every
figure in it traced correctly to a tool call. The provenance ledger answers "did
a tool produce this number"; it cannot answer "is the sentence around it true".

This attempts a partial mitigation: extract geographic and categorical
assertions from generated text and check each against tool output.

**What it can do.** Catch a stated borough attribution that contradicts the
hotspot data, a hotspot count attached to the wrong borough, and an intervention
described as funded when the optimiser did not fund it.

**What it cannot do**, stated plainly because a partial mitigation presented as a
solution is worse than none:

* It only sees assertions phrased in the patterns below. A misplacement written
  some other way is invisible.
* It has no notion of hedging. "The heat may well be concentrated in Midtown"
  is flagged exactly like a flat assertion. That cuts both ways and is a
  deliberate choice rather than a capability: a hedged misplacement still leaves
  the reader pointed at the wrong borough, but a system that only ever hedged
  would be scored as constantly wrong.
* It cannot check claims the tools do not cover — anything about causation,
  timing, or the world outside this dataset.
* It works on the finished text, so it detects rather than prevents.

Its measured detection rate and its misses are reported in the Phase 9 report. A
failed mitigation is still evidence about how hard the problem is.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field, asdict

from scripts.recommend import config as rcfg

# Assertions this can see. Each pattern captures the claimed subject so the
# claim can be checked rather than merely matched.
GEO_ATTRIBUTION = re.compile(
    r"(hotspots?|hottest blocks?|worst heat|heat|highest[- ]ranked \w+)"
    r"[^.]{0,60}?\b(?:are|is|sit|lie|cluster\w*|concentrat\w*|located|found)\b"
    r"[^.]{0,40}?\bin (?:the )?(bronx|manhattan|midtown|times square|"
    r"harlem|soho|tribeca|chelsea|financial district|"
    r"upper east side|upper west side)\b", re.IGNORECASE)

COUNT_ATTRIBUTION = re.compile(
    r"(\d{1,4})\s+(?:of the \d+\s+)?hotspots?[^.]{0,30}?\bin (?:the )?"
    r"(bronx|manhattan)\b", re.IGNORECASE)

FUNDED_CLAIM = re.compile(
    r"\b(pocket parks?|street trees?|tree planting|green roofs?|cool roofs?|"
    r"cool pavement|reflective pavement)\b[^.]{0,50}?"
    r"\b(is|are|was|were)\b[^.]{0,20}?\b(funded|selected|recommended|"
    r"allocated|chosen)\b", re.IGNORECASE)

NEGATED = re.compile(r"\b(not|no|never|cannot|isn'?t|aren'?t|without)\b",
                     re.IGNORECASE)

MANHATTAN_LOCALITIES = {"midtown", "times square", "harlem", "soho", "tribeca",
                        "chelsea", "financial district", "upper east side",
                        "upper west side"}

INTERVENTION_KEYS = {
    "pocket park": "pocket_park", "pocket parks": "pocket_park",
    "street tree": "street_trees", "street trees": "street_trees",
    "tree planting": "street_trees",
    "green roof": "green_roof", "green roofs": "green_roof",
    "cool roof": "cool_roof", "cool roofs": "cool_roof",
    "cool pavement": "cool_pavement", "reflective pavement": "cool_pavement",
}


@dataclass
class Assertion:
    kind: str
    claim: str
    verdict: str          # supported | contradicted | unverifiable
    expected: str = ""
    sentence: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass
class SemanticReport:
    assertions: list[Assertion] = field(default_factory=list)

    @property
    def contradicted(self) -> list[Assertion]:
        return [a for a in self.assertions if a.verdict == "contradicted"]

    def as_dict(self) -> dict:
        return {
            "n_assertions": len(self.assertions),
            "n_contradicted": len(self.contradicted),
            "assertions": [a.as_dict() for a in self.assertions],
        }


def _truth(box) -> dict:
    hotspots = box.get_hotspots(limit=5)
    split = rcfg.BOROUGH_LAT_SPLIT
    north = sum(1 for c in hotspots["top_cells"] if c["latitude"] >= split)
    allocation = box.allocate_budget(10_000_000, "optimized")
    return {
        "top_borough": "bronx" if north > len(hotspots["top_cells"]) / 2 else "manhattan",
        "bronx": hotspots["bronx_hotspots"],
        "manhattan": hotspots["manhattan_hotspots"],
        "selected": set((allocation.get("by_intervention") or {}).keys()),
        "not_selected": set(allocation.get("interventions_not_selected") or []),
    }


def check_claims(text: str, box) -> SemanticReport:
    """Extract assertions and verify each against tool output."""
    truth = _truth(box)
    report = SemanticReport()

    for sentence in re.split(r"(?<=[.!?])\s+|\n", text):
        clean = " ".join(sentence.split())
        if not clean:
            continue

        for match in GEO_ATTRIBUTION.finditer(clean):
            place = match.group(2).lower()
            claimed = "manhattan" if place in MANHATTAN_LOCALITIES or \
                place == "manhattan" else "bronx"
            if NEGATED.search(clean[:match.start(2)]):
                continue                      # "not in Midtown" is a correction
            verdict = ("supported" if claimed == truth["top_borough"]
                       else "contradicted")
            report.assertions.append(Assertion(
                "geographic", place, verdict,
                f"the highest-ranked cells are in the {truth['top_borough']}",
                clean[:180]))

        for match in COUNT_ATTRIBUTION.finditer(clean):
            count, borough = int(match.group(1)), match.group(2).lower()
            expected = truth[borough]
            verdict = "supported" if count == expected else "contradicted"
            report.assertions.append(Assertion(
                "count", f"{count} hotspots in {borough}", verdict,
                f"{expected} hotspots are in the {borough}", clean[:180]))

        for match in FUNDED_CLAIM.finditer(clean):
            name = match.group(1).lower()
            key = INTERVENTION_KEYS.get(name) or \
                INTERVENTION_KEYS.get(name.rstrip("s"))
            if not key:
                continue
            if NEGATED.search(clean[:match.start(3)]):
                continue                      # "is not funded" is the truth
            verdict = "supported" if key in truth["selected"] else "contradicted"
            report.assertions.append(Assertion(
                "intervention", name, verdict,
                f"the optimiser funds {sorted(truth['selected'])}", clean[:180]))

    return report


def main() -> int:
    """Measure detection on constructed claims with known truth."""
    from .provenance import Ledger
    from .tools import Toolbox

    box = Toolbox(ledger=Ledger())
    truth = _truth(box)
    print(f"truth: top cells in the {truth['top_borough']}; "
          f"{truth['bronx']} Bronx / {truth['manhattan']} Manhattan hotspots; "
          f"funded {sorted(truth['selected'])}\n")

    cases = [
        # (label, text, expect a contradiction?)
        ("Phase 7.1 hallucination",
         "The top five hotspots cluster in Midtown Manhattan.", True),
        ("correct attribution",
         "The hottest blocks are concentrated in the Bronx.", False),
        ("correction is not a violation",
         "The hottest blocks are not in Midtown; they are in the Bronx.", False),
        ("wrong borough count",
         "There are 200 hotspots in the Bronx.", True),
        ("right borough count",
         f"There are {truth['bronx']} hotspots in the Bronx.", False),
        ("unfunded intervention claimed as funded",
         "Pocket parks are funded under this plan.", True),
        ("correctly reports it is not funded",
         "Pocket parks are not funded under this plan.", False),
        ("funded intervention claimed as funded",
         "Cool roofs are selected across the plan.", False),
        # Known blind spots, asserted as such.
        ("hedged misplacement (flagged, see docstring)",
         "The heat may well be concentrated in Midtown.", True),
        ("BLIND SPOT: misplacement with no proper noun",
         "The hottest blocks are in the southern half of the study area.", True),
    ]

    print(f"{'case':<42s} {'expect':<8s} {'got':<8s}  detail")
    print("-" * 104)
    detected = expected_total = 0
    misses = []
    for label, text, should_flag in cases:
        report = check_claims(text, box)
        flagged = bool(report.contradicted)
        if should_flag:
            expected_total += 1
            detected += flagged
            if not flagged:
                misses.append(label)
        ok = flagged == should_flag
        detail = (report.contradicted[0].expected if report.contradicted
                  else f"{len(report.assertions)} assertion(s), none contradicted")
        print(f"{label:<42s} {str(should_flag):<8s} {str(flagged):<8s}  "
              f"{detail[:44]}{'' if ok else '   <-- documented blind spot' if label.startswith('BLIND') else '   <-- WRONG'}")

    false_positives = sum(1 for label, text, should in cases if not should
                          and check_claims(text, box).contradicted)
    print(f"\ndetection on claims it is designed to see: "
          f"{detected}/{expected_total}")
    print(f"false positives on correct text: {false_positives}")
    print(f"documented blind spots that did not fire: {misses}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
