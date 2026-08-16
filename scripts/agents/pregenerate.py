"""Pre-generate agentic and scripted responses for the dashboard.

The browser makes no LLM calls and runs no pipeline: it loads this static JSON.
Both conditions are generated here, for the same queries, so the side-by-side
comparison on the page is genuine rather than a mock-up.

Usage
-----
    python -m scripts.agents.pregenerate
"""

from __future__ import annotations

import argparse
import json
import time

from . import config as cfg
from . import scripted_pipeline
from .eval_queries import QUERIES
from .report import build

# A representative spread for the dashboard — one per band plus the headline.
DASHBOARD_QUERY_IDS = ["S1", "S3", "C1", "M1", "P1", "P2", "A1", "A2"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", default=None,
                        help="override LLM_PROVIDER for this generation run")
    args = parser.parse_args()

    picks = [q for q in QUERIES if q.id in DASHBOARD_QUERY_IDS]
    responses = []

    print(f"{'id':<4s} {'band':<15s} {'guard':<6s} {'fid':>6s} {'tools':>6s} {'agents':>7s}  query")
    print("-" * 104)

    for query in picks:
        started = time.perf_counter()
        briefing = build(query.text, backend_name=args.provider)
        agentic_ms = (time.perf_counter() - started) * 1000

        started = time.perf_counter()
        scripted = scripted_pipeline.run(query.text)
        scripted_ms = (time.perf_counter() - started) * 1000

        guard = briefing.guardrail
        responses.append({
            "id": query.id,
            "band": query.band,
            "query": query.text,
            "expects": list(query.expects),
            "guardrail_under_test": query.guardrail_under_test,
            "agentic": {
                "backend": briefing.backend,
                "model": briefing.model,
                "markdown": briefing.markdown,
                "trace": briefing.payload["trace"],
                "guardrail": guard.as_dict(),
                "provenance": briefing.payload["provenance"],
                "citations": briefing.payload["citations"],
                "tool_calls": [c.summary() for c in briefing.ledger.calls],
                "n_tool_calls": len(briefing.ledger.calls),
                "runtime_ms": round(agentic_ms, 1),
                "scope": briefing.payload["scope"],
            },
            "scripted": {
                "markdown": scripted["markdown"],
                "trace": scripted["trace"],
                "guardrail": scripted["guardrail"],
                "n_tool_calls": len(scripted["ledger"]["calls"]),
                "runtime_ms": round(scripted_ms, 1),
                "capabilities": scripted["capabilities"],
            },
        })

        print(f"{query.id:<4s} {query.band:<15s} "
              f"{'PASS' if guard.passed else 'FAIL':<6s} "
              f"{guard.fidelity_rate:5.1f}% {len(briefing.ledger.calls):>6d} "
              f"{len(briefing.payload['trace']):>7d}  {query.text[:40]}")

    payload = {
        "generated": time.strftime("%Y-%m-%d %H:%M"),
        "backend": responses[0]["agentic"]["backend"] if responses else "template",
        "model": responses[0]["agentic"].get("model", "") if responses else "",
        "principle": ("Agents orchestrate; they do not compute. Every number in "
                      "every response below was produced by verified pipeline code "
                      "and is traceable to the tool call that produced it."),
        "n_queries": len(responses),
        "aggregate": {
            "agentic_pass_rate": round(
                sum(r["agentic"]["guardrail"]["passed"] for r in responses)
                / max(len(responses), 1) * 100, 1),
            "agentic_mean_fidelity": round(
                sum(r["agentic"]["guardrail"]["numeric_fidelity_pct"] for r in responses)
                / max(len(responses), 1), 1),
            "scripted_pass_rate": round(
                sum(r["scripted"]["guardrail"]["passed"] for r in responses)
                / max(len(responses), 1) * 100, 1),
            "scripted_mean_fidelity": round(
                sum(r["scripted"]["guardrail"]["numeric_fidelity_pct"] for r in responses)
                / max(len(responses), 1), 1),
            "agentic_mean_tool_calls": round(
                sum(r["agentic"]["n_tool_calls"] for r in responses)
                / max(len(responses), 1), 1),
            "scripted_mean_tool_calls": round(
                sum(r["scripted"]["n_tool_calls"] for r in responses)
                / max(len(responses), 1), 1),
        },
        "responses": responses,
    }

    cfg.AGENT_RESPONSES_JSON.parent.mkdir(parents=True, exist_ok=True)
    cfg.AGENT_RESPONSES_JSON.write_text(json.dumps(payload, indent=1), encoding="utf-8")

    agg = payload["aggregate"]
    print(f"\nagentic  : {agg['agentic_pass_rate']}% pass, "
          f"{agg['agentic_mean_fidelity']}% mean fidelity, "
          f"{agg['agentic_mean_tool_calls']} tool calls avg")
    print(f"scripted : {agg['scripted_pass_rate']}% pass, "
          f"{agg['scripted_mean_fidelity']}% mean fidelity, "
          f"{agg['scripted_mean_tool_calls']} tool calls avg")
    print(f"\nWrote {cfg.AGENT_RESPONSES_JSON.relative_to(cfg.REPO_ROOT).as_posix()} "
          f"({cfg.AGENT_RESPONSES_JSON.stat().st_size / 1e6:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
