"""Phase 8 ablation harness: does the agentic layer earn its complexity?

Design
------
A 2x2, run over the 20 pre-registered evaluation queries with repeats:

    arm     : agentic | scripted
    backend : gemini_no_thinking | template

The arm contrast is always taken **at a fixed backend**. That is the point of the
2x2: comparing `agentic+gemini` against `scripted+template` would measure "has an
LLM at all" alongside "has orchestration", and only the second is under test.

Backend choice, per the Phase 7.1 constraints:

* `gemini_no_thinking` — gemini-3-flash-preview with `thinking_budget=0`. The only
  live configuration Phase 7.1 measured at 100% fidelity on high verbosity (1,944
  numbers judged, 0 untraced). Claude Haiku failed 0/20 in every Phase 7.1
  condition by transforming numbers, and would bury any orchestration difference
  under numeric-transformation noise.
* `template` — fully deterministic control. Gives a noise floor of exactly zero
  and shows what the arm contrast looks like with generation held constant.

Repeats: every live condition is a distribution, never a single run. No live
provider reproduces its own output even at temperature 0 (Phase 7.1 §8), so a
single run is not a result. Template conditions are repeated too — to *verify*
they are deterministic rather than to assume it.

Every call's `truncated` flag is recorded before any fidelity rate is, because
Phase 7.1 reached a wrong conclusion by confusing truncation with hallucination.

Usage
-----
    python -m scripts.ablation.run_ablation                     # everything
    python -m scripts.ablation.run_ablation --conditions agentic_template
    python -m scripts.ablation.run_ablation --repeats 3 --queries S1 C1
"""

from __future__ import annotations

import argparse
import json
import os
import time
import traceback

from scripts.agents import config as cfg
from scripts.agents import llm_provider as lp
from scripts.agents.agents import parse_scope
from scripts.agents.eval_queries import QUERIES
from . import metrics

OUT_DIR = cfg.REPO_ROOT / "docs" / "ablation"

# name -> (arm, provider, environment the provider needs)
CONDITIONS: dict[str, tuple[str, str, dict]] = {
    # Phase 8 arms. `agentic` is renamed `regex` in the reporting because that
    # is what its routing is, but the condition names are kept so the Phase 8
    # files remain directly comparable.
    "agentic_gemini":   ("agentic",  "gemini",   {"GEMINI_THINKING_BUDGET": "0"}),
    "scripted_gemini":  ("scripted", "gemini",   {"GEMINI_THINKING_BUDGET": "0"}),
    "agentic_template": ("agentic",  "template", {}),
    "scripted_template": ("scripted", "template", {}),

    # Phase 9 third arm: same graph, routing decided by a model.
    #
    # `llm_routed_template` deliberately pairs an LLM router with a
    # deterministic generator. That is not a contradiction — it is the point.
    # Routing and generation are separate effects, and pairing a live router
    # with a template writer isolates the routing one completely: any
    # difference from `agentic_template` is the decision, since the prose is
    # produced by identical code.
    "llm_routed_gemini":   ("llm_routed", "gemini",   {"GEMINI_THINKING_BUDGET": "0"}),
    "llm_routed_template": ("llm_routed", "template", {"GEMINI_THINKING_BUDGET": "0"}),
}

# The router always needs a live provider, even when generation is templated.
ROUTER_PROVIDER = "gemini"


def run_once(arm: str, provider: str, query, repeat: int) -> dict:
    """One (arm, backend, query, repeat) cell, fully recorded."""
    # The scope the QUERY implies, used to judge scope fidelity. It is a
    # property of the question, identical for every arm, and is not the arm's
    # own routing decision — that is judged separately by routing_accuracy.
    implied = parse_scope(query.text)
    borough, budget = implied["borough"], implied["budget_usd"]
    if query.band == "false_premise":
        # A false premise naming a place must not narrow the analysis, so there
        # is no scope to be faithful to. routing_accuracy judges these instead.
        borough = None

    lp.reset_records()
    started = time.perf_counter()
    routing_failed, arm_scope = False, None

    try:
        if arm in ("agentic", "llm_routed"):
            from scripts.agents.report import build
            router = "llm" if arm == "llm_routed" else "regex"
            briefing = build(query.text, backend_name=provider, router=router,
                             router_provider=ROUTER_PROVIDER if router == "llm" else None)
            arm_scope = briefing.payload["scope"]
            text = briefing.markdown
            guard = briefing.guardrail.as_dict()
            n_tools = len(briefing.ledger.calls)
            n_agents = len(briefing.payload["trace"])
            model = briefing.model
            citations = briefing.payload.get("citations", [])
        else:
            from scripts.agents import scripted_pipeline
            result = scripted_pipeline.run(query.text, backend_name=provider)
            text = result["markdown"]
            guard = result["guardrail"]
            n_tools = len(result["ledger"]["calls"])
            n_agents = len(result["trace"])
            model = result.get("model", "")
            citations = []
    except Exception as exc:
        # A routing failure is a result about LLM routing, recorded as such
        # rather than smoothed over by falling back to the regex router.
        from scripts.agents.llm_router import RoutingError
        routing_failed = isinstance(exc, RoutingError)
        return {
            "arm": arm, "provider": provider, "id": query.id, "band": query.band,
            "repeat": repeat, "ok": False, "routing_failed": routing_failed,
            "error": f"{type(exc).__name__}: {exc}"[:300],
            "traceback": traceback.format_exc()[-600:],
        }

    wall_ms = (time.perf_counter() - started) * 1000
    usage = lp.summarise_calls()
    scored = metrics.evaluate(text, query, borough, budget, arm_scope)

    return {
        "arm": arm, "provider": provider, "model": model,
        "id": query.id, "band": query.band, "query": query.text,
        "repeat": repeat, "ok": True,
        "borough_requested": borough,

        # correctness
        "scope_fidelity": scored["scope_fidelity"]["value"],
        "scope_applicable": borough is not None,
        "query_answered": scored["query_answered"]["value"],
        "query_answered_pass": scored["query_answered"]["passed"],
        "numeric_fidelity_pct": guard["numeric_fidelity_pct"],
        "numbers_checked": guard["numbers_checked"],
        "numbers_traced": guard["numbers_traced"],
        "guardrail_passed": guard["passed"],
        "refusal": scored["refusal"]["value"],
        "semantic_misplacement": scored["semantic_misplacement"]["value"],
        "false_premise_challenged": scored["false_premise_challenged"]["value"],
        "routing_accuracy": scored["routing_accuracy"]["value"],
        "routing_failed": routing_failed,
        "arm_scope": arm_scope,

        # quality
        "completeness": scored["completeness"]["value"],
        "citations": scored["citations"]["value"],

        # efficiency
        "tool_calls": n_tools,
        "agents": n_agents,
        "wall_ms": round(wall_ms, 1),
        "cost_usd": usage["total_cost_usd"],
        "llm_calls": usage["calls"],
        "truncated_calls": usage.get("truncated_calls", 0),
        "thinking_tokens": usage.get("thinking_tokens", 0),
        "retries": usage["retries"],

        # audit trail
        "violations": guard["violations"],
        "metric_detail": scored,
        "grounding_citations": citations,
        "text": text,
        "chars": len(text),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--conditions", nargs="*", default=list(CONDITIONS))
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--queries", nargs="*", default=None,
                        help="query ids; default is all 20")
    args = parser.parse_args()

    picks = [q for q in QUERIES if args.queries is None or q.id in args.queries]
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for name in args.conditions:
        if name not in CONDITIONS:
            print(f"unknown condition {name!r}; valid: {', '.join(CONDITIONS)}")
            return 1
        arm, provider, environment = CONDITIONS[name]

        # Set the provider environment explicitly so the condition is
        # self-documenting and reproducible from the record alone.
        previous = {k: os.environ.get(k) for k in environment}
        os.environ.update(environment)

        rows = []
        print(f"\n=== {name}: arm={arm} backend={provider} "
              f"env={environment or '{}'} "
              f"{len(picks)} queries x {args.repeats} repeats ===")
        print(f"{'id':<4s} {'band':<15s} {'rep':>3s} {'scope':>6s} {'ans':>5s} "
              f"{'fid':>6s} {'n':>4s} {'tools':>5s} {'ms':>7s} {'trunc':>5s}")
        print("-" * 78)

        for query in picks:
            for repeat in range(args.repeats):
                row = run_once(arm, provider, query, repeat)
                rows.append(row)
                if not row["ok"]:
                    print(f"{query.id:<4s} {query.band:<15s} {repeat:>3d} ERROR "
                          f"{row['error'][:52]}")
                    continue
                scope = ("-" if not row["scope_applicable"]
                         else ("OK" if row["scope_fidelity"] else "WRONG"))
                print(f"{row['id']:<4s} {row['band']:<15s} {repeat:>3d} "
                      f"{scope:>6s} {row['query_answered']:>5.2f} "
                      f"{row['numeric_fidelity_pct']:>5.1f}% "
                      f"{row['numbers_checked']:>4d} {row['tool_calls']:>5d} "
                      f"{row['wall_ms']:>7.0f} {row['truncated_calls']:>5d}")

        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

        payload = {
            "condition": name, "arm": arm, "provider": provider,
            "provider_env": environment,
            "repeats": args.repeats, "n_queries": len(picks),
            "generated": time.strftime("%Y-%m-%d %H:%M"),
            "rows": rows,
        }
        out = OUT_DIR / f"{name}.json"
        out.write_text(json.dumps(payload, indent=1), encoding="utf-8")
        ok = [r for r in rows if r["ok"]]
        print(f"  -> {len(ok)}/{len(rows)} ok, "
              f"${sum(r['cost_usd'] for r in ok):.4f}, "
              f"wrote {out.relative_to(cfg.REPO_ROOT).as_posix()}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
