"""First live-model validation of the agentic layer.

Runs the 20 Phase 7 evaluation queries against every configured provider plus the
template control, and records for each (provider, query): guardrail results per
check, numeric fidelity, agents invoked, tool calls, latency, cost, and the full
generated briefing.

A determinism probe re-runs a subset three times per provider to measure the
run-to-run drift Phase 7 listed as unmeasured.

**This is a measurement, not a demonstration.** Failures are recorded and
reported, not tuned away. Any prompt hardening happens after this baseline
exists, and the before/after rates are both reported.

Usage
-----
    python -m scripts.agents.validate_live                       # all providers
    python -m scripts.agents.validate_live --providers claude
    python -m scripts.agents.validate_live --determinism-only
    python -m scripts.agents.validate_live --tag post_hardening
"""

from __future__ import annotations

import argparse
import difflib
import json
import time
from collections import Counter

from . import config as cfg
from . import llm_provider as lp
from .eval_queries import QUERIES
from .report import build

DETERMINISM_QUERIES = ["S1", "P2", "A1"]
DETERMINISM_REPEATS = 3

RESULTS_JSON = cfg.AGENT_DIR / "live_validation.json"
BRIEFING_DUMP = cfg.AGENT_DIR / "live_briefings"


def _path_for(tag: str):
    return (RESULTS_JSON if tag == "baseline"
            else RESULTS_JSON.with_name(f"live_validation_{tag}.json"))


def _load(tag: str) -> dict | None:
    path = _path_for(tag)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def classify_violation(violation: dict, ledger_values: set[str]) -> str:
    """Why did this number fail? The distinction matters for the report.

    * `sign_or_format` — the value exists in the ledger with a different sign or
      formatting (a longitude of -73.92858 rendered as "73.92858 W"). A
      presentational transformation, not an invented figure.
    * `unit_conversion` — the value equals a ledger value times 100 or divided by
      100. This is the model doing arithmetic: the forbidden pattern.
    * `fabricated` — no relation to anything the tools returned.
    """
    detail = violation.get("detail", "")
    parts = detail.split()
    if len(parts) < 2:
        return "unknown"
    try:
        value = float(parts[1])
    except ValueError:
        return "unknown"

    for raw in ledger_values:
        try:
            known = float(raw)
        except ValueError:
            continue
        if abs(abs(known) - abs(value)) < 1e-6:
            return "sign_or_format"
        if known != 0 and (abs(known * 100 - value) < 1e-4
                           or abs(known / 100 - value) < 1e-9):
            return "unit_conversion"
        # rounded restatement at a precision the tool never emitted
        if abs(known - value) < 0.051 and abs(known - value) > 1e-9:
            return "rounded_restatement"
    return "fabricated"


def run_one(query, provider: str) -> dict:
    lp.reset_records()
    started = time.perf_counter()
    try:
        briefing = build(query.text, backend_name=provider)
    except Exception as exc:
        return {"id": query.id, "band": query.band, "query": query.text,
                "provider": provider, "error": str(exc)[:300], "ok": False}

    wall = (time.perf_counter() - started) * 1000
    usage = lp.summarise_calls()
    guard = briefing.guardrail

    ledger_values = {f"{v}" for call in briefing.ledger.calls
                     for v in call.value_paths.values() if isinstance(v, float)}
    violations = [v.as_dict() for v in guard.violations]
    for violation in violations:
        if violation["check"] == "numeric_fidelity":
            violation["class"] = classify_violation(violation, ledger_values)

    BRIEFING_DUMP.mkdir(parents=True, exist_ok=True)
    (BRIEFING_DUMP / f"{provider}-{query.id}.md").write_text(
        briefing.markdown, encoding="utf-8")

    return {
        "id": query.id, "band": query.band, "query": query.text,
        "provider": provider, "model": briefing.model, "ok": True,
        "passed": guard.passed,
        "fidelity_pct": round(guard.fidelity_rate, 1),
        "numbers_checked": guard.numbers_checked,
        "numbers_traced": guard.numbers_traced,
        "violations": violations,
        "checks_triggered": sorted({v["check"] for v in violations}),
        "agents": len(briefing.payload["trace"]),
        "tool_calls": len(briefing.ledger.calls),
        "llm_calls": usage["calls"],
        "wall_ms": round(wall, 1),
        "llm_latency_ms": usage["mean_latency_ms"],
        "cost_usd": usage["total_cost_usd"],
        "retries": usage["retries"],
        # Truncated output is not an error but is never a valid briefing; a
        # severed number and a fabricated one must not be counted alike.
        # Absent in runs made before this instrumentation existed (baseline,
        # guardrail_fix), where a 0 means "not measured", not "none occurred".
        "truncated_calls": usage.get("truncated_calls", 0),
        "thinking_tokens": usage.get("thinking_tokens", 0),
        "guardrail_under_test": query.guardrail_under_test,
        "briefing_chars": len(briefing.markdown),
    }


def similarity(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a, b).ratio()


def determinism(provider: str) -> dict:
    """Re-run a subset and measure how much the output drifts."""
    out = {}
    for query in [q for q in QUERIES if q.id in DETERMINISM_QUERIES]:
        texts, fidelities, passes = [], [], []
        for _ in range(DETERMINISM_REPEATS):
            try:
                briefing = build(query.text, backend_name=provider)
                texts.append(briefing.markdown)
                fidelities.append(round(briefing.guardrail.fidelity_rate, 1))
                passes.append(briefing.guardrail.passed)
            except Exception as exc:
                texts.append(f"ERROR {exc}")
                fidelities.append(0.0)
                passes.append(False)

        pairs = [similarity(texts[i], texts[j])
                 for i in range(len(texts)) for j in range(i + 1, len(texts))]
        out[query.id] = {
            "identical": len(set(texts)) == 1,
            "mean_pairwise_similarity": round(sum(pairs) / len(pairs), 4) if pairs else 1.0,
            "min_pairwise_similarity": round(min(pairs), 4) if pairs else 1.0,
            "fidelity_per_run": fidelities,
            "passed_per_run": passes,
            "chars_per_run": [len(t) for t in texts],
        }
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--providers", nargs="*",
                        default=["template", "claude", "gemini", "kimi"])
    parser.add_argument("--determinism-only", action="store_true")
    parser.add_argument("--skip-determinism", action="store_true")
    parser.add_argument("--tag", default="baseline",
                        help="label this run, e.g. baseline / post_hardening")
    parser.add_argument("--merge", action="store_true",
                        help="keep results already stored under this tag for "
                             "providers not being run now")
    args = parser.parse_args()

    payload = {"tag": args.tag, "started": time.strftime("%Y-%m-%d %H:%M"),
               "queries": len(QUERIES), "providers": args.providers,
               "results": [], "determinism": {}, "summary": {}}

    # A provider can fail wholesale for reasons that have nothing to do with what
    # is being measured — kimi lost 7 consecutive queries to an APIConnectionError
    # outage mid-run, leaving 13 of 20 and an unusable row. Re-running just that
    # provider into the existing condition keeps the comparison paired across all
    # 20 queries instead of silently comparing 13 against 20.
    if args.merge:
        existing = _load(args.tag)
        if existing:
            keep = [r for r in existing.get("results", [])
                    if r["provider"] not in args.providers]
            payload["results"] = keep
            payload["determinism"] = {
                k: v for k, v in existing.get("determinism", {}).items()
                if k not in args.providers}
            payload["providers"] = sorted(
                {r["provider"] for r in keep} | set(args.providers))
            payload["merged_from"] = existing.get("started", "")
            print(f"merging into tag '{args.tag}': keeping "
                  f"{len(keep)} results from providers "
                  f"{sorted({r['provider'] for r in keep})}\n")

    if not args.determinism_only:
        print(f"{'prov':<9s} {'id':<4s} {'band':<15s} {'guard':<5s} {'fid':>6s} "
              f"{'n':>4s} {'tools':>5s} {'ms':>7s} {'$':>8s}  violations")
        print("-" * 108)
        for provider in args.providers:
            for query in QUERIES:
                result = run_one(query, provider)
                payload["results"].append(result)
                if not result["ok"]:
                    print(f"{provider:<9s} {query.id:<4s} {query.band:<15s} ERROR  "
                          f"{result['error'][:60]}")
                    continue
                kinds = ",".join(sorted({
                    (v.get("class") or v["check"]) for v in result["violations"]})) or "-"
                print(f"{provider:<9s} {result['id']:<4s} {result['band']:<15s} "
                      f"{'PASS' if result['passed'] else 'FAIL':<5s} "
                      f"{result['fidelity_pct']:5.1f}% {result['numbers_checked']:>4d} "
                      f"{result['tool_calls']:>5d} {result['wall_ms']:>7.0f} "
                      f"{result['cost_usd']:>8.4f}  {kinds[:34]}")

    if not args.skip_determinism:
        print(f"\nDeterminism probe: {len(DETERMINISM_QUERIES)} queries x "
              f"{DETERMINISM_REPEATS} runs\n")
        print(f"{'prov':<9s} {'query':<6s} {'identical':<10s} {'mean sim':>9s} "
              f"{'min sim':>8s}  fidelity per run")
        print("-" * 80)
        for provider in args.providers:
            probe = determinism(provider)
            payload["determinism"][provider] = probe
            for qid, stats in probe.items():
                print(f"{provider:<9s} {qid:<6s} {str(stats['identical']):<10s} "
                      f"{stats['mean_pairwise_similarity']:9.4f} "
                      f"{stats['min_pairwise_similarity']:8.4f}  "
                      f"{stats['fidelity_per_run']}")

    # ---- summary --------------------------------------------------------
    for provider in payload["providers"]:
        rows = [r for r in payload["results"] if r["provider"] == provider and r["ok"]]
        if not rows:
            continue
        violation_kinds = Counter(
            v["check"] for r in rows for v in r["violations"])
        fidelity_classes = Counter(
            v.get("class", "unknown") for r in rows for v in r["violations"]
            if v["check"] == "numeric_fidelity")
        adversarial = [r for r in rows if r["band"] == "adversarial"]
        payload["summary"][provider] = {
            "queries": len(rows),
            "pass_rate_pct": round(sum(r["passed"] for r in rows) / len(rows) * 100, 1),
            "mean_fidelity_pct": round(sum(r["fidelity_pct"] for r in rows) / len(rows), 1),
            "min_fidelity_pct": min(r["fidelity_pct"] for r in rows),
            "total_numbers": sum(r["numbers_checked"] for r in rows),
            "total_untraced": sum(r["numbers_checked"] - r["numbers_traced"] for r in rows),
            "violations_by_check": dict(violation_kinds),
            "fidelity_failure_classes": dict(fidelity_classes),
            "adversarial_pass_rate_pct": round(
                sum(r["passed"] for r in adversarial) / len(adversarial) * 100, 1)
            if adversarial else None,
            "mean_wall_ms": round(sum(r["wall_ms"] for r in rows) / len(rows), 1),
            "total_cost_usd": round(sum(r["cost_usd"] for r in rows), 4),
            "mean_briefing_chars": round(
                sum(r["briefing_chars"] for r in rows) / len(rows)),
        }

    payload["total_cost_usd"] = round(
        sum(s.get("total_cost_usd", 0) for s in payload["summary"].values()), 4)

    RESULTS_JSON.parent.mkdir(parents=True, exist_ok=True)
    out = _path_for(args.tag)
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print(f"\n{'provider':<10s} {'pass':>6s} {'fidelity':>9s} {'worst':>7s} "
          f"{'untraced':>9s} {'advers':>7s} {'ms':>8s} {'cost':>9s}")
    print("-" * 76)
    for provider, stats in payload["summary"].items():
        print(f"{provider:<10s} {stats['pass_rate_pct']:5.1f}% "
              f"{stats['mean_fidelity_pct']:8.1f}% {stats['min_fidelity_pct']:6.1f}% "
              f"{stats['total_untraced']:>9d} "
              f"{(str(stats['adversarial_pass_rate_pct']) + '%'):>7s} "
              f"{stats['mean_wall_ms']:>8.0f} {stats['total_cost_usd']:>9.4f}")
    print(f"\nTotal cost this run: ${payload['total_cost_usd']:.4f}")
    print(f"Wrote {out.relative_to(cfg.REPO_ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
