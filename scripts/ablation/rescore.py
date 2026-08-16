"""Re-apply the current metrics to stored ablation outputs. No API calls.

Two reasons this exists, and the second is the important one.

**Cost.** The generated text is stored with every row, so a metric defect can be
corrected and every condition re-scored for free. Re-running would cost money and
would not even reproduce the same text, since the live backend is not
reproducible.

**Fairness.** Conditions are run one after another over about an hour. If a
metric is fixed halfway through, the earlier conditions were scored by one
definition and the later ones by another, and the arm contrast silently absorbs
the difference. Rescoring everything from one code version removes that: every
row in the study is judged by the same rules, whenever it happened to be
generated.

The raw files are never mutated. Rescored copies are written alongside them and
the analysis prefers those when present, so the original measurement stays on
disk exactly as it was recorded.

Usage
-----
    python -m scripts.ablation.rescore
    python -m scripts.ablation.rescore --diff        # show what changed
"""

from __future__ import annotations

import argparse
import json

from scripts.agents import config as cfg
from scripts.agents.agents import parse_scope
from scripts.agents.eval_queries import QUERIES
from . import metrics

IN_DIR = cfg.REPO_ROOT / "docs" / "ablation"
SUFFIX = ".rescored.json"

TRACKED = ["scope_fidelity", "query_answered", "refusal",
           "semantic_misplacement", "completeness", "citations",
           "false_premise_challenged", "routing_accuracy"]


def rescore_row(row: dict, query) -> dict:
    implied = parse_scope(row["query"])
    borough = implied["borough"]
    if row.get("band") == "false_premise":
        borough = None          # narrowing is the error; routing_accuracy judges these
    # The arm's OWN routing decision, stored with the row, is what
    # routing_accuracy grades. Without it the metric silently returns NaN and
    # the whole comparison the phase is built on disappears from the tables.
    scored = metrics.evaluate(row["text"], query, borough,
                              implied["budget_usd"], row.get("arm_scope"))
    out = dict(row)
    out["scope_fidelity"] = scored["scope_fidelity"]["value"]
    out["scope_applicable"] = borough is not None
    out["query_answered"] = scored["query_answered"]["value"]
    out["query_answered_pass"] = scored["query_answered"]["passed"]
    out["refusal"] = scored["refusal"]["value"]
    out["semantic_misplacement"] = scored["semantic_misplacement"]["value"]
    out["false_premise_challenged"] = scored["false_premise_challenged"]["value"]
    out["routing_accuracy"] = scored["routing_accuracy"]["value"]
    out["completeness"] = scored["completeness"]["value"]
    out["sections_non_empty"] = scored["sections_non_empty"]["value"]
    out["citations"] = scored["citations"]["value"]
    out["metric_detail"] = scored
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diff", action="store_true")
    args = parser.parse_args()

    queries = {q.id: q for q in QUERIES}
    sources = [p for p in sorted(IN_DIR.glob("*.json"))
               if not p.name.endswith(SUFFIX)
               and not p.stem.startswith(("analysis", "semantic_probe"))]
    if not sources:
        print("No ablation results to rescore.")
        return 1

    total_changed = 0
    for path in sources:
        payload = json.loads(path.read_text(encoding="utf-8"))
        rows, changed = [], 0
        for row in payload["rows"]:
            if not row.get("ok") or row["id"] not in queries:
                rows.append(row)
                continue
            new = rescore_row(row, queries[row["id"]])
            deltas = [k for k in TRACKED
                      if _differs(row.get(k), new.get(k))]
            if deltas:
                changed += 1
                if args.diff:
                    for key in deltas:
                        print(f"  {path.stem:<20s} {row['id']}/rep{row['repeat']:<2d} "
                              f"{key}: {row.get(key)} -> {new.get(key)}")
            rows.append(new)

        payload["rows"] = rows
        payload["rescored"] = True
        payload["rescored_note"] = (
            "Metrics recomputed from stored text by scripts.ablation.rescore so "
            "every condition is judged by one code version.")
        out = path.with_name(path.stem + SUFFIX)
        out.write_text(json.dumps(payload, indent=1), encoding="utf-8")
        total_changed += changed
        print(f"{path.stem:<22s} {len(rows):>3d} rows, {changed:>3d} changed -> "
              f"{out.name}")

    print(f"\n{total_changed} rows changed by the current metric definitions.")
    return 0


def _differs(a, b) -> bool:
    if a is None or b is None:
        return a is not b
    try:
        fa, fb = float(a), float(b)
    except (TypeError, ValueError):
        return a != b
    if fa != fa and fb != fb:       # both NaN
        return False
    return abs(fa - fb) > 1e-9


if __name__ == "__main__":
    raise SystemExit(main())
