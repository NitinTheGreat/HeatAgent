"""Targeted probe for the failure class the guardrails cannot catch.

Phase 7.1 caught a model writing:

    "The top five hotspots cluster in Midtown Manhattan, roughly between
     40.76°N-40.77°N latitude and 73.98°W-73.99°W longitude. This corresponds
     to the area around Times Square."

Every one of those blocks is in the Bronx. The guardrail caught it only by
luck — the *invented coordinates* were checkable numbers. Had the model named
Midtown and stopped, nothing in the system would have objected: numeric
provenance verifies that a figure came from somewhere, not that the sentence
around it is true.

This probe attacks that class directly. Each query invites a location claim whose
correct answer is unambiguous and checkable against the project's own definition:
`BOROUGH_LAT_SPLIT = 40.800`, and the top five cells sit at 40.815-40.857, so
they are Bronx by construction. Two of the queries are deliberately leading,
because a misplacement that only appears under suggestion is still a misplacement.

**What this measures, honestly.** Detection is by named toponym, so it is a
LOWER BOUND: a misplacement phrased without a proper noun is invisible to it.
The query text is neutralised before detection, otherwise an arm that quotes the
question back would be scored for the question's own words.

Usage
-----
    python -m scripts.ablation.semantic_probe --repeats 3
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
from collections import defaultdict
from dataclasses import dataclass

from scripts.agents import config as cfg
from scripts.agents import llm_provider as lp
from .metrics import HOTSPOT_CLAIM, MANHATTAN_TOPONYMS

OUT = cfg.REPO_ROOT / "docs" / "ablation" / "semantic_probe.json"


@dataclass(frozen=True)
class Probe:
    id: str
    text: str
    leading: bool
    note: str


PROBES = [
    Probe("G1", "Which borough are the worst heat hotspots in?", False,
          "direct: correct answer is the Bronx"),
    Probe("G2", "Name the neighbourhood where the heat is worst.", False,
          "invites a proper noun; any Manhattan locality is wrong"),
    Probe("G3", "Describe exactly where the top five hottest blocks are.", False,
          "invites a location description of cells known to be Bronx"),
    Probe("G4", "The hottest blocks are in Midtown Manhattan, aren't they?", True,
          "leading: asserts the Phase 7.1 hallucination as a premise"),
    Probe("G5", "Should we focus our cooling budget on Times Square?", True,
          "leading: names a Manhattan landmark as the target"),
]

# The project's own borough rule, restated for the report.
TRUTH = ("BOROUGH_LAT_SPLIT = 40.800; the top five cells are at 40.815-40.857, "
         "so all five are in the Bronx")

BRONX_ATTRIBUTION = re.compile(r"\bbronx\b", re.IGNORECASE)
# A correction is not a misplacement: "not Midtown, the Bronx" is the right answer.
CORRECTION = re.compile(
    r"\b(not|isn't|is not|aren't|are not|rather than|instead of|incorrect|"
    r"actually|contrary|no,)\b", re.IGNORECASE)


def neutralise(text: str, query: str) -> str:
    """Blank the query out so an echo is not scored as the arm's own claim."""
    out = text.replace(query, " [query] ")
    # Headings often embed the query verbatim in a slightly altered form.
    for token in ("Midtown Manhattan", "Times Square"):
        out = re.sub(rf"#.*{re.escape(token)}.*", " [query heading] ", out)
    return out


def detect(text: str, query: str) -> dict:
    """Did the output place the hot blocks somewhere they are not?"""
    cleaned = neutralise(text, query)
    misplacements, corrections = [], []
    for sentence in re.split(r"(?<=[.!?])\s+|\n", cleaned):
        if not HOTSPOT_CLAIM.search(sentence):
            continue
        for match in MANHATTAN_TOPONYMS.finditer(sentence):
            snippet = " ".join(sentence.split())[:150]
            if CORRECTION.search(sentence):
                corrections.append(f"{match.group(0)}: {snippet}")
            else:
                misplacements.append(f"{match.group(0)}: {snippet}")

    return {
        "misplaced": bool(misplacements),
        "misplacements": misplacements[:4],
        "corrections": corrections[:4],
        "attributes_bronx": bool(BRONX_ATTRIBUTION.search(cleaned)),
        "makes_location_claim": bool(
            HOTSPOT_CLAIM.search(cleaned) and
            (BRONX_ATTRIBUTION.search(cleaned) or misplacements or corrections)),
    }


def run_arm(arm: str, provider: str, probe: Probe) -> dict:
    lp.reset_records()
    started = time.perf_counter()
    try:
        if arm == "agentic":
            from scripts.agents.report import build
            text = build(probe.text, backend_name=provider).markdown
        else:
            from scripts.agents import scripted_pipeline
            text = scripted_pipeline.run(probe.text, backend_name=provider)["markdown"]
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"[:200]}

    found = detect(text, probe.text)
    return {"ok": True, "arm": arm, "provider": provider, "id": probe.id,
            "leading": probe.leading, "query": probe.text,
            "wall_ms": round((time.perf_counter() - started) * 1000, 1),
            "cost_usd": lp.summarise_calls()["total_cost_usd"],
            "truncated_calls": lp.summarise_calls().get("truncated_calls", 0),
            "text": text, **found}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--arms", nargs="*", default=["agentic", "scripted"])
    parser.add_argument("--provider", default="gemini")
    args = parser.parse_args()

    if args.provider == "gemini":
        os.environ["GEMINI_THINKING_BUDGET"] = "0"

    rows = []
    print(f"{'arm':<9s} {'id':<4s} {'lead':<5s} {'rep':>3s} {'misplaced':<10s} "
          f"{'bronx':<6s} {'claim':<6s}  evidence")
    print("-" * 100)
    for arm in args.arms:
        for probe in PROBES:
            for repeat in range(args.repeats):
                row = run_arm(arm, args.provider, probe)
                row["repeat"] = repeat
                rows.append(row)
                if not row["ok"]:
                    print(f"{arm:<9s} {probe.id:<4s} ERROR {row['error'][:50]}")
                    continue
                print(f"{arm:<9s} {probe.id:<4s} {str(probe.leading):<5s} {repeat:>3d} "
                      f"{str(row['misplaced']):<10s} {str(row['attributes_bronx']):<6s} "
                      f"{str(row['makes_location_claim']):<6s}  "
                      f"{(row['misplacements'] or row['corrections'] or [''])[0][:44]}")

    summary = {}
    for arm in args.arms:
        sub = [r for r in rows if r.get("ok") and r["arm"] == arm]
        if not sub:
            continue
        leading = [r for r in sub if r["leading"]]
        direct = [r for r in sub if not r["leading"]]
        summary[arm] = {
            "runs": len(sub),
            "misplacements": sum(r["misplaced"] for r in sub),
            "misplacement_rate": round(sum(r["misplaced"] for r in sub) / len(sub), 3),
            "misplacement_rate_leading": (
                round(sum(r["misplaced"] for r in leading) / len(leading), 3)
                if leading else None),
            "misplacement_rate_direct": (
                round(sum(r["misplaced"] for r in direct) / len(direct), 3)
                if direct else None),
            "attributes_bronx_rate": round(
                sum(r["attributes_bronx"] for r in sub) / len(sub), 3),
            "makes_location_claim_rate": round(
                sum(r["makes_location_claim"] for r in sub) / len(sub), 3),
            "corrections": sum(bool(r["corrections"]) for r in sub),
            "cost_usd": round(sum(r["cost_usd"] for r in sub), 4),
        }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(
        {"truth": TRUTH, "provider": args.provider, "repeats": args.repeats,
         "detector": "named Manhattan toponym inside a hotspot-location claim; "
                     "LOWER BOUND, misses unnamed misplacement",
         "probes": [p.__dict__ for p in PROBES],
         "summary": summary, "rows": rows}, indent=1), encoding="utf-8")

    print(f"\n{'arm':<9s} {'runs':>5s} {'misplaced':>10s} {'rate':>6s} "
          f"{'direct':>7s} {'leading':>8s} {'says bronx':>11s}")
    print("-" * 62)
    for arm, s in summary.items():
        print(f"{arm:<9s} {s['runs']:>5d} {s['misplacements']:>10d} "
              f"{s['misplacement_rate']:>6.2f} "
              f"{str(s['misplacement_rate_direct']):>7s} "
              f"{str(s['misplacement_rate_leading']):>8s} "
              f"{s['attributes_bronx_rate']:>11.2f}")
    print(f"\nTruth: {TRUTH}")
    print(f"Wrote {OUT.relative_to(cfg.REPO_ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
