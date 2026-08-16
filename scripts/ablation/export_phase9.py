"""Build the Phase 9 dashboard payload: three orchestration strategies compared.

Writes its own file rather than overwriting Phase 8's. The dashboard convention
in this project is that a finished phase's page is never edited again, and that
only holds if the data it loads is left alone too.

Everything here is computed by the same functions that produce the report
tables, so the page and the report cannot disagree.

Usage
-----
    python -m scripts.ablation.export_phase9
"""

from __future__ import annotations

import json
import statistics as st
import time

from scripts.agents import config as cfg
from scripts.agents.eval_queries import QUERIES
from . import analysis

OUT = cfg.REPO_ROOT / "web" / "layers" / "phase9_results.json"
ROUTING_LOG = cfg.REPO_ROOT / "docs" / "agent_runs" / "routing_decisions.jsonl"

CHART_METRICS = ["scope_fidelity", "false_premise_challenged", "routing_accuracy",
                 "query_answered", "refusal_targeted", "numeric_fidelity_pct",
                 "tool_calls", "wall_ms"]

# The showcase. Phase 8 §6 found this exact query turning the system's best
# capability against it, so it is the single most illustrative example here.
SHOWCASE_ID = "FP1"

STRATEGIES = [
    {"arm": "scripted", "name": "No orchestration",
     "how": "Runs the same six tool calls in the same order every time and never "
            "reads the question beyond its budget.",
     "buys": "Perfect reproducibility and the lowest cost. It cannot answer about "
             "one borough, cannot decline anything, and cannot be argued with — "
             "which occasionally makes it accidentally right."},
    {"arm": "regex", "name": "Rule-based routing",
     "how": "Reads the question with regular expressions to pick a borough, a "
            "budget and an intent, then runs only the agents that intent needs.",
     "buys": "Correct scope handling and targeted refusals, cheaply and "
             "predictably. It cannot tell a request from an assertion, which is "
             "how a leading question once made it answer about the wrong borough."},
    {"arm": "llm_routed", "name": "Model-decided routing",
     "how": "A model reads the question and returns a structured routing "
            "decision — scope, budget, intents — validated against the allowed "
            "set before anything runs. It decides what to call; it never "
            "computes a number.",
     "buys": "Judgement about what the question is actually asking. It costs an "
             "extra call per query and, like every live component here, does not "
             "reproduce exactly between runs."},
]


def band_series(runs: dict, backend: str) -> dict:
    out: dict = {}
    band_of = {q.id: q.band for q in QUERIES}
    present = [a for a in analysis.ARM_ORDER if f"{a}_{backend}" in runs]

    for metric in CHART_METRICS:
        out[metric] = {"label": analysis.METRICS[metric][0],
                       "higher_is_better": analysis.METRICS[metric][1],
                       "bands": {}}
        for band in analysis.BANDS:
            entry = {}
            for arm in present:
                per_query, lo, hi = [], [], []
                for qid, vals in analysis.cells(runs[f"{arm}_{backend}"], metric).items():
                    if band_of.get(qid) != band:
                        continue
                    per_query.append(st.mean(vals))
                    lo.append(min(vals))
                    hi.append(max(vals))
                if per_query:
                    entry[analysis.ARMS[arm]] = {
                        "mean": round(st.mean(per_query), 4),
                        "min": round(min(lo), 4), "max": round(max(hi), 4),
                        "n_queries": len(per_query),
                    }
            out[metric]["bands"][band] = entry
    return out


def query_rows(runs: dict, backend: str) -> list[dict]:
    rows = []
    for query in QUERIES:
        entry = {"id": query.id, "band": query.band, "text": query.text,
                 "expects": list(query.expects),
                 "premise_truth": query.premise_truth, "arms": {}}
        for arm in analysis.ARM_ORDER:
            name = f"{arm}_{backend}"
            if name not in runs:
                continue
            got = [r for r in runs[name]["rows"]
                   if r.get("ok") and r["id"] == query.id]
            if not got:
                continue
            first = got[0]
            entry["arms"][analysis.ARMS[arm]] = {
                "markdown": first["text"],
                "scope_fidelity": first.get("scope_fidelity"),
                "scope_applicable": first.get("scope_applicable"),
                "false_premise_challenged": first.get("false_premise_challenged"),
                "routing_accuracy": first.get("routing_accuracy"),
                "arm_scope": first.get("arm_scope"),
                "query_answered": first.get("query_answered"),
                "numeric_fidelity_pct": first.get("numeric_fidelity_pct"),
                "numbers_checked": first.get("numbers_checked"),
                "guardrail_passed": first.get("guardrail_passed"),
                "violations": first.get("violations", [])[:6],
                "tool_calls": first.get("tool_calls"),
                "wall_ms": round(st.mean(r["wall_ms"] for r in got), 1),
                "cost_usd": round(st.mean(r["cost_usd"] for r in got), 5),
                "repeats": len(got),
            }
        rows.append(entry)
    return rows


def routing_decisions(limit: int = 60) -> list[dict]:
    """What the model actually decided, so the step is visible not implied."""
    if not ROUTING_LOG.exists():
        return []
    seen, out = set(), []
    for line in reversed(ROUTING_LOG.read_text(encoding="utf-8").splitlines()):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            continue
        key = record.get("query")
        if not key or key in seen:
            continue
        seen.add(key)
        out.append({
            "query": key,
            "ok": record.get("ok", False),
            "decision": record.get("decision"),
            "problems": record.get("problems", []),
            "error": record.get("error"),
            "latency_ms": record.get("latency_ms"),
            "cost_usd": record.get("cost_usd"),
        })
        if len(out) >= limit:
            break
    return list(reversed(out))


def main() -> int:
    runs = analysis.load()
    if not runs:
        print("No ablation results yet.")
        return 1
    backend = "gemini" if "llm_routed_gemini" in runs else "template"

    determinism = {}
    for name, run in runs.items():
        varied = total = 0
        for metric in analysis.OUTPUT_METRICS:
            for vals in analysis.cells(run, metric).values():
                if len(vals) > 1:
                    total += 1
                    varied += (max(vals) - min(vals)) > 1e-9
        determinism[name] = {"cells": total, "varying": varied,
                             "reproducible": varied == 0}

    failures = {}
    for name, run in runs.items():
        rows = run["rows"]
        failures[name] = {
            "routing_failures": sum(1 for r in rows if r.get("routing_failed")),
            "errors": sum(1 for r in rows if not r.get("ok")),
            "runs": len(rows),
        }

    cost = {}
    for arm in analysis.ARM_ORDER:
        name = f"{arm}_{backend}"
        if name not in runs:
            continue
        ok = [r for r in runs[name]["rows"] if r.get("ok")]
        if not ok:
            continue
        cost[analysis.ARMS[arm]] = {
            "cost_per_query": round(sum(r["cost_usd"] for r in ok) / len(ok), 5),
            "mean_latency_s": round(st.mean(r["wall_ms"] for r in ok) / 1000, 2),
            "mean_tool_calls": round(st.mean(r["tool_calls"] for r in ok), 2),
            "runs": len(ok),
        }

    rows = query_rows(runs, backend)
    showcase = next((r for r in rows if r["id"] == SHOWCASE_ID), None)

    payload = {
        "generated": time.strftime("%Y-%m-%d %H:%M"),
        "backend": backend,
        "conditions": {n: {"arm": r["arm"], "provider": r["provider"],
                           "repeats": r["repeats"], "n_queries": r["n_queries"]}
                       for n, r in runs.items()},
        "determinism": determinism,
        "failures": failures,
        "noise_floor": {m: analysis.noise_floor(runs, m) for m in CHART_METRICS},
        "bands": band_series(runs, backend),
        "queries": rows,
        "showcase": showcase,
        "routing_decisions": routing_decisions(),
        "strategies": STRATEGIES,
        "cost": cost,
        "principle": ("All three strategies share the same tools, the same "
                      "provenance ledger, the same guardrails and — at a fixed "
                      "backend — the same prose generator. Only the routing "
                      "decision differs."),
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    print(f"backend={backend} conditions={len(runs)} queries={len(rows)} "
          f"routing decisions={len(payload['routing_decisions'])}")
    print(f"Wrote {OUT.relative_to(cfg.REPO_ROOT).as_posix()} "
          f"({OUT.stat().st_size/1e6:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
