"""Build the Phase 8 dashboard payload from the raw ablation results.

The browser does no analysis: it loads this file. Everything in it is computed
from docs/ablation/*.json by the same functions that produce the report tables,
so the page and the report cannot disagree.

Error bars are the min-max range across repeats, not a standard error. With three
repeats a standard error would imply more precision than three points support,
and the honest visual is "here is the spread we actually observed".

Usage
-----
    python -m scripts.ablation.export_dashboard
"""

from __future__ import annotations

import json
import statistics as st
import time
from collections import defaultdict

from scripts.agents import config as cfg
from scripts.agents.eval_queries import QUERIES
from . import analysis

OUT = cfg.REPO_ROOT / "web" / "layers" / "ablation_results.json"

# What the page charts, in display order.
CHART_METRICS = ["scope_fidelity", "query_answered", "refusal_targeted",
                 "numeric_fidelity_pct", "completeness", "tool_calls"]


def band_series(runs: dict, backend: str) -> dict:
    """Per band, per metric, per arm: mean plus the observed spread."""
    out: dict = {}
    band_of = {q.id: q.band for q in QUERIES}

    for metric in CHART_METRICS:
        out[metric] = {"label": analysis.METRICS[metric][0],
                       "higher_is_better": analysis.METRICS[metric][1],
                       "bands": {}}
        for band in analysis.BANDS:
            entry = {}
            for arm in ("agentic", "scripted"):
                name = f"{arm}_{backend}"
                if name not in runs:
                    continue
                per_query = []
                lo, hi = [], []
                for qid, vals in analysis.cells(runs[name], metric).items():
                    if band_of.get(qid) != band:
                        continue
                    per_query.append(st.mean(vals))
                    lo.append(min(vals))
                    hi.append(max(vals))
                if per_query:
                    entry[arm] = {
                        "mean": round(st.mean(per_query), 4),
                        "min": round(min(lo), 4),
                        "max": round(max(hi), 4),
                        "n_queries": len(per_query),
                    }
            out[metric]["bands"][band] = entry
    return out


def query_pairs(runs: dict, backend: str) -> list[dict]:
    """One entry per query, holding both arms' first-repeat output side by side."""
    pairs = []
    for query in QUERIES:
        entry = {"id": query.id, "band": query.band, "text": query.text,
                 "expects": list(query.expects), "arms": {}}
        for arm in ("agentic", "scripted"):
            name = f"{arm}_{backend}"
            if name not in runs:
                continue
            rows = [r for r in runs[name]["rows"]
                    if r.get("ok") and r["id"] == query.id]
            if not rows:
                continue
            first = rows[0]
            entry["arms"][arm] = {
                "markdown": first["text"],
                "scope_fidelity": first.get("scope_fidelity"),
                "scope_applicable": first.get("scope_applicable"),
                "scope_detail": first["metric_detail"]["scope_fidelity"],
                "query_answered": first.get("query_answered"),
                "answered_detail": first["metric_detail"]["query_answered"],
                "refusal_targeted": first["metric_detail"]
                                         .get("refusal_targeted", {}).get("value"),
                "refusal_detail": first["metric_detail"].get("refusal_targeted", {}),
                "numeric_fidelity_pct": first.get("numeric_fidelity_pct"),
                "numbers_checked": first.get("numbers_checked"),
                "guardrail_passed": first.get("guardrail_passed"),
                "violations": first.get("violations", [])[:6],
                "completeness": first.get("completeness"),
                "semantic_misplacement": first.get("semantic_misplacement"),
                "tool_calls": first.get("tool_calls"),
                "agents": first.get("agents"),
                "wall_ms": round(st.mean(r["wall_ms"] for r in rows), 1),
                "cost_usd": round(st.mean(r["cost_usd"] for r in rows), 5),
                "repeats": len(rows),
                "fidelity_per_repeat": [r["numeric_fidelity_pct"] for r in rows],
            }
        pairs.append(entry)
    return pairs


def what_it_bought(runs: dict, backend: str) -> dict:
    """Plain-language wins, ties and costs — including where nothing was gained."""
    wins, ties = [], []
    for metric in CHART_METRICS + ["semantic_misplacement"]:
        for band in analysis.BANDS:
            result = analysis.contrast(runs, metric, backend, band)
            if not result:
                continue
            better = analysis.METRICS[metric][1]
            diff = result["mean_diff"]
            label = analysis.METRICS[metric][0]
            if abs(diff) <= max(result["noise_floor_max"], 1e-9):
                if metric in ("scope_fidelity", "query_answered", "refusal_targeted"):
                    ties.append({"metric": label, "band": band,
                                 "detail": "no difference beyond measurement noise"})
                continue
            if better is None:
                continue
            gained = (diff > 0) == better
            (wins if gained else ties).append({
                "metric": label, "band": band,
                "agentic": result["agentic_mean"],
                "scripted": result["scripted_mean"],
                "diff": diff,
                "queries": result["n_queries"],
                "detail": ("agentic better" if gained else "scripted better"),
            })

    cost = {}
    for arm in ("agentic", "scripted"):
        name = f"{arm}_{backend}"
        if name not in runs:
            continue
        ok = [r for r in runs[name]["rows"] if r.get("ok")]
        cost[arm] = {
            "total_cost_usd": round(sum(r["cost_usd"] for r in ok), 4),
            "cost_per_query": round(sum(r["cost_usd"] for r in ok) / max(len(ok), 1), 5),
            "mean_latency_s": round(st.mean(r["wall_ms"] for r in ok) / 1000, 2),
            "mean_tool_calls": round(st.mean(r["tool_calls"] for r in ok), 2),
            "runs": len(ok),
        }
    return {"wins": wins, "ties": ties, "cost": cost}


def main() -> int:
    runs = analysis.load()
    if not runs:
        print("No ablation results yet.")
        return 1

    backend = "gemini" if "agentic_gemini" in runs else "template"

    determinism = {}
    for name, run in runs.items():
        varied = total = 0
        # Output metrics only. Latency and cost jitter on every run of every
        # condition, so including them would report the deterministic template
        # arms as non-reproducible while their briefings are byte-identical.
        for metric in analysis.OUTPUT_METRICS:
            for vals in analysis.cells(run, metric).values():
                if len(vals) > 1:
                    total += 1
                    varied += (max(vals) - min(vals)) > 1e-9
        determinism[name] = {"cells": total, "varying": varied,
                             "reproducible": varied == 0}

    payload = {
        "generated": time.strftime("%Y-%m-%d %H:%M"),
        "backend": backend,
        "conditions": {n: {"arm": r["arm"], "provider": r["provider"],
                           "provider_env": r.get("provider_env", {}),
                           "repeats": r["repeats"], "n_queries": r["n_queries"]}
                       for n, r in runs.items()},
        "determinism": determinism,
        "noise_floor": {m: analysis.noise_floor(runs, m) for m in CHART_METRICS},
        "headline": [analysis.contrast(runs, m, backend)
                     for m in analysis.METRICS
                     if analysis.contrast(runs, m, backend)],
        "bands": band_series(runs, backend),
        "queries": query_pairs(runs, backend),
        "bought": what_it_bought(runs, backend),
        "principle": ("Both arms share the same tools, provenance ledger and "
                      "guardrails, and at a fixed backend they share the same prose "
                      "generator. Any difference below is orchestration and nothing "
                      "else."),
    }

    probe = cfg.REPO_ROOT / "docs" / "ablation" / "semantic_probe.json"
    if probe.exists():
        data = json.loads(probe.read_text(encoding="utf-8"))
        payload["semantic_probe"] = {"summary": data["summary"],
                                     "truth": data["truth"],
                                     "detector": data["detector"],
                                     "probes": data["probes"]}

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    print(f"backend={backend}  conditions={len(runs)}  queries={len(payload['queries'])}")
    print(f"wins={len(payload['bought']['wins'])} ties={len(payload['bought']['ties'])}")
    print(f"Wrote {OUT.relative_to(cfg.REPO_ROOT).as_posix()} "
          f"({OUT.stat().st_size/1e6:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
