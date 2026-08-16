"""Re-audit stored briefings with the current guardrails. No API calls.

Comparing two validation runs cannot isolate a guardrail change, because a live
model writes different text every time — §8 of the Phase 7.1 report measures that
directly. A run-to-run delta therefore mixes "the guardrail changed" with "the
model said something else this time", and the second effect is larger.

This isolates the first. It takes the briefings a run already produced, rebuilds
the provenance ledger for each query, and re-runs the *current* checks over the
*identical* text. Same words, two guardrail versions, so the difference is the
guardrail and nothing else.

Rebuilding the ledger rather than storing it is sound because tool selection is
rule-based routing over the query, not a model decision: the same query calls the
same tools with the same arguments regardless of which backend wrote the prose.

Usage
-----
    python -m scripts.agents.recheck --dir live_briefings_baseline --against baseline
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter

from . import config as cfg
from . import guardrails
from .eval_queries import QUERIES
from .report import build

# The checked body ends where the generated appendix begins — report.py runs
# guardrails.check(body, ...) and only then appends provenance and violations.
# Re-checking the whole file would audit the appendix's own tables too.
APPENDIX_MARKER = "## Provenance appendix"


def body_of(markdown: str) -> str:
    head = markdown.split(APPENDIX_MARKER)[0]
    return head.rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", default="live_briefings_baseline",
                        help="briefing directory under docs/agent_runs/")
    parser.add_argument("--against", default="baseline",
                        help="tag of the run those briefings came from")
    parser.add_argument("--providers", nargs="*",
                        default=["template", "claude", "gemini", "kimi"])
    args = parser.parse_args()

    briefing_dir = cfg.AGENT_DIR / args.dir
    if not briefing_dir.exists():
        print(f"No such directory: {briefing_dir}")
        return 1

    stored = cfg.AGENT_DIR / ("live_validation.json" if args.against == "baseline"
                              else f"live_validation_{args.against}.json")
    old = {}
    if stored.exists():
        payload = json.loads(stored.read_text(encoding="utf-8"))
        old = {(r["provider"], r["id"]): r
               for r in payload.get("results", []) if r.get("ok")}

    queries = {q.id: q for q in QUERIES}
    ledgers: dict[str, object] = {}

    rows = []
    print(f"{'prov':<9s} {'id':<4s} {'then':>7s} {'now':>7s} {'d':>6s} "
          f"{'was':<5s} {'is':<5s}  changed")
    print("-" * 74)

    for provider in args.providers:
        for qid, query in queries.items():
            path = briefing_dir / f"{provider}-{qid}.md"
            if not path.exists():
                continue
            if qid not in ledgers:
                ledgers[qid] = build(query.text, backend_name="template").ledger
            ledger = ledgers[qid]

            text = body_of(path.read_text(encoding="utf-8"))
            now = guardrails.check(text, ledger, query=query.text)

            before = old.get((provider, qid))
            then_fid = before["fidelity_pct"] if before else None
            then_pass = before["passed"] if before else None
            now_fid = round(now.fidelity_rate, 1)

            delta = None if then_fid is None else round(now_fid - then_fid, 1)
            flipped = "" if then_pass is None or then_pass == now.passed else (
                "FIXED" if now.passed else "BROKE")
            rows.append({
                "provider": provider, "id": qid,
                "then_fidelity": then_fid, "now_fidelity": now_fid,
                "then_passed": then_pass, "now_passed": now.passed,
                "now_violations": [v.as_dict() for v in now.violations],
                "flipped": flipped,
            })
            print(f"{provider:<9s} {qid:<4s} "
                  f"{('-' if then_fid is None else f'{then_fid:6.1f}'):>7s} "
                  f"{now_fid:6.1f}% "
                  f"{('-' if delta is None else f'{delta:+.1f}'):>6s} "
                  f"{str(then_pass):<5s} {str(now.passed):<5s}  {flipped}")

    print()
    for provider in args.providers:
        sub = [r for r in rows if r["provider"] == provider]
        if not sub:
            continue
        scored = [r for r in sub if r["then_fidelity"] is not None]
        fixed = sum(r["flipped"] == "FIXED" for r in sub)
        broke = sum(r["flipped"] == "BROKE" for r in sub)
        print(f"{provider:<9s} {len(sub):>2d} briefings re-checked | "
              f"pass {sum(r['then_passed'] for r in scored)} -> "
              f"{sum(r['now_passed'] for r in sub)} | "
              f"fixed {fixed}, broke {broke}")

    kinds = Counter(v["check"] for r in rows for v in r["now_violations"])
    print(f"\nviolations under current guardrails: {dict(kinds) or 'none'}")

    out = cfg.AGENT_DIR / f"recheck_{args.against}.json"
    out.write_text(json.dumps({"against": args.against, "dir": args.dir,
                               "rows": rows}, indent=2), encoding="utf-8")
    print(f"Wrote {out.relative_to(cfg.REPO_ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
