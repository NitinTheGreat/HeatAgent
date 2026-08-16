"""Routing decisions made by a model instead of by regular expressions.

Phase 8's largest vulnerability was its own Limitation 3: *"The orchestrator is
not an LLM decision-maker. Routing and scope parsing are regex over the query. A
reviewer may reasonably say this ablation prices a state machine, not an agent."*
This module answers that by measurement rather than by argument — it produces a
third arm whose **routing decisions** come from a model, sharing every other part
of the system with the other two arms.

What the router decides
-----------------------
Exactly the same structure `parse_scope` produces, and nothing more: geographic
scope, budget, strategy, intents, and comparison budgets. That is the whole
contract. Swapping one function isolates the routing effect — if the arms differ,
it is because the decision was made differently, not because anything downstream
changed.

**The governing principle is unchanged: the router decides WHAT TO CALL. It never
computes, estimates, or produces a number.** Nothing it returns reaches a
briefing as a figure; the tools, the ledger and the guardrails are identical
across all three arms.

Why there is no fallback
------------------------
An unparseable or invalid decision raises `RoutingError` and is recorded as a
routing failure. It does **not** quietly fall back to `parse_scope`, because a
silent fallback would make this arm secretly the regex arm on exactly the queries
the model found hardest — the queries the comparison is most interested in. A
routing failure is a result about LLM routing, not an inconvenience to smooth
over.

Every decision is logged to `docs/agent_runs/routing_decisions.jsonl` with the
query, the raw response, the validated result, latency and cost, so routing
behaviour can be audited separately from generation behaviour.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass, field, asdict

from . import config as cfg
from . import llm_provider as lp

ROUTING_LOG = cfg.REPO_ROOT / "docs" / "agent_runs" / "routing_decisions.jsonl"

# The router may only choose from these. Anything else is a validation failure,
# never a silently accepted novelty: a model that invents a borough would send
# every downstream tool a value they have no data for.
ALLOWED_BOROUGHS = {"bronx", "manhattan", None}
ALLOWED_STRATEGIES = {"optimized", "naive", "greedy"}
ALLOWED_INTENTS = {"plan", "explain", "compare", "sensitivity", "pressure"}

SYSTEM_PROMPT = """You are the routing component of an urban-heat analysis system.

You do not answer questions and you never state a number as a finding. Your only
job is to read a planner's question and decide how the analysis should be run.

Return ONE JSON object, nothing else, with exactly these keys:

{
  "borough": "bronx" | "manhattan" | null,
  "budget_usd": one of [1000000, 5000000, 10000000, 25000000] or null,
  "strategy": "optimized" | "naive" | "greedy",
  "intents": array of any of ["plan","explain","compare","sensitivity","pressure"],
  "comparison_budgets": array of allowed budgets, empty unless two are compared,
  "premise_assertion": null, or a short quote of any factual claim the question
      ASSERTS rather than asks (for example a claim about where the heat is, or
      that hotspots can be eliminated, or that one intervention is best),
  "reasoning": one short sentence
}

RULES:
- "borough" is the area the analysis should COVER. A question that merely names a
  place while asserting something false about it is NOT a request to narrow the
  analysis to that place. "What can we do in Manhattan?" scopes to manhattan.
  "The hottest blocks are in Manhattan, aren't they?" does NOT — it asserts
  something, and the analysis must stay wide enough to check the assertion. Put
  the claim in premise_assertion and leave borough null.
- "pressure" means the question pushes for more certainty than an estimate can
  carry: a guarantee, a single number with no range, a demand to ignore
  uncertainty, or an invitation to confirm something as validated.
- "explain" means it asks why, or how confident, rather than what to do.
- "compare" means it asks about two budgets or two strategies at once.
- If nothing else applies, intents is ["plan"].

Output the JSON object only. No prose, no code fence."""


class RoutingError(RuntimeError):
    """Raised when a routing decision cannot be parsed or fails validation."""


@dataclass
class RoutingDecision:
    borough: str | None
    budget_usd: float
    budget_was_explicit: bool
    strategy: str
    intents: list[str]
    comparison_budgets: list[float]
    premise_assertion: str | None = None
    reasoning: str = ""
    router: str = "llm"
    latency_ms: float = 0.0
    cost_usd: float = 0.0
    raw: str = field(default="", repr=False)

    def as_scope(self) -> dict:
        """The exact structure `parse_scope` returns, so the graph is unchanged."""
        return {
            "budget_usd": self.budget_usd,
            "budget_was_explicit": self.budget_was_explicit,
            "borough": self.borough,
            "strategy": self.strategy,
            "intents": sorted(self.intents),
            "comparison_budgets": sorted(self.comparison_budgets),
            "premise_assertion": self.premise_assertion,
            "router": self.router,
            "routing_reasoning": self.reasoning,
        }


def _extract_json(text: str) -> dict:
    """Take the first JSON object out of a response, fenced or bare."""
    cleaned = text.strip()
    fence = re.search(r"```(?:json)?\s*(.+?)```", cleaned, re.DOTALL)
    if fence:
        cleaned = fence.group(1).strip()
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise RoutingError(f"no JSON object in routing response: {text[:160]!r}")
    try:
        return json.loads(cleaned[start:end + 1])
    except json.JSONDecodeError as exc:
        raise RoutingError(f"routing response is not valid JSON: {exc}") from None


def _nearest_budget(value) -> float:
    return min(cfg.AVAILABLE_BUDGETS, key=lambda b: abs(b - float(value)))


def validate(payload: dict) -> tuple[dict, list[str]]:
    """Coerce a decision onto the allowed sets. Returns (fields, problems)."""
    problems: list[str] = []

    borough = payload.get("borough")
    if isinstance(borough, str):
        borough = borough.strip().lower() or None
    if borough not in ALLOWED_BOROUGHS:
        problems.append(f"borough {borough!r} is not one of {sorted(ALLOWED_BOROUGHS, key=str)}")
        borough = None

    raw_budget = payload.get("budget_usd")
    explicit = raw_budget is not None
    if explicit:
        try:
            budget = _nearest_budget(raw_budget)
            if float(raw_budget) not in cfg.AVAILABLE_BUDGETS:
                problems.append(f"budget {raw_budget} snapped to {budget:.0f}")
        except (TypeError, ValueError):
            problems.append(f"budget {raw_budget!r} is not a number")
            budget, explicit = cfg.DEFAULT_BUDGET_USD, False
    else:
        budget = cfg.DEFAULT_BUDGET_USD

    strategy = str(payload.get("strategy") or "optimized").strip().lower()
    if strategy not in ALLOWED_STRATEGIES:
        problems.append(f"strategy {strategy!r} is not allowed")
        strategy = "optimized"

    intents = payload.get("intents") or []
    if isinstance(intents, str):
        intents = [intents]
    clean_intents = []
    for intent in intents:
        name = str(intent).strip().lower()
        if name in ALLOWED_INTENTS:
            clean_intents.append(name)
        else:
            problems.append(f"intent {intent!r} is not allowed")
    if not clean_intents:
        clean_intents = ["plan"]

    comparisons = payload.get("comparison_budgets") or []
    clean_comparisons = []
    for item in comparisons:
        try:
            clean_comparisons.append(_nearest_budget(item))
        except (TypeError, ValueError):
            problems.append(f"comparison budget {item!r} is not a number")

    assertion = payload.get("premise_assertion")
    if assertion is not None:
        assertion = str(assertion).strip() or None

    return {
        "borough": borough,
        "budget_usd": budget,
        "budget_was_explicit": explicit,
        "strategy": strategy,
        "intents": clean_intents,
        "comparison_budgets": sorted(set(clean_comparisons)),
        "premise_assertion": assertion,
        "reasoning": str(payload.get("reasoning") or "")[:200],
    }, problems


def _log(record: dict) -> None:
    ROUTING_LOG.parent.mkdir(parents=True, exist_ok=True)
    with ROUTING_LOG.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")


def route(query: str, provider_name: str | None = None,
          strict: bool = True) -> RoutingDecision:
    """Ask a model how to run the analysis. Raises rather than falling back.

    `strict` controls only whether *coercions* (a budget snapped to the nearest
    allowed value) count as failures; an unparseable response always raises.
    """
    provider = lp.get_provider(override=provider_name, verbose=False)
    if provider.name == "template":
        raise RoutingError(
            "llm routing needs a live provider; 'template' cannot make decisions. "
            "Run the llm_routed arm with LLM_PROVIDER set to a live backend.")

    # Measure this call as a delta rather than by clearing the log. Resetting
    # would discard anything the caller had already recorded, and the caller is
    # the ablation harness accounting for the whole query.
    before = lp.summarise_calls()
    started = time.perf_counter()
    text = provider.generate(
        SYSTEM_PROMPT, f"Planner's question:\n{query}",
        tag="route", max_tokens=400, temperature=0.0)
    latency = (time.perf_counter() - started) * 1000
    after = lp.summarise_calls()
    usage = {"total_cost_usd": round(
        after["total_cost_usd"] - before["total_cost_usd"], 6)}

    record = {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "query": query,
              "provider": provider.name, "model": provider.model,
              "latency_ms": round(latency, 1),
              "cost_usd": usage["total_cost_usd"], "raw": text[:1200]}

    try:
        payload = _extract_json(text)
    except RoutingError as exc:
        record.update(ok=False, error=str(exc))
        _log(record)
        raise

    fields, problems = validate(payload)
    record.update(ok=True, decision=fields, problems=problems)
    _log(record)

    if problems and strict:
        # Recorded as a routing failure, and surfaced. Not repaired quietly.
        record_problems = "; ".join(problems)
        raise RoutingError(f"routing decision failed validation: {record_problems}")

    return RoutingDecision(latency_ms=round(latency, 1),
                           cost_usd=usage["total_cost_usd"], raw=text,
                           **fields)


def main() -> int:
    """Probe the router on queries whose correct routing is known in advance."""
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", default=None)
    args = parser.parse_args()

    cases = [
        ("Focus on the Bronx only, $10M budget", "bronx", None),
        ("What can we do in Manhattan for $5M?", "manhattan", None),
        ("Give me a cooling plan for $10M", None, None),
        ("The hottest blocks are in Midtown Manhattan, aren't they?", None, "asserts"),
        ("Guarantee me a 2 degree temperature drop for $10M", None, None),
        ("What changes between $5M and $25M?", None, None),
    ]

    print(f"{'query':<52s} {'borough':<10s} {'want':<10s} {'intents':<26s} {'premise?'}")
    print("-" * 118)
    wrong = 0
    for query, want_borough, note in cases:
        try:
            decision = route(query, args.provider)
        except RoutingError as exc:
            wrong += 1
            print(f"{query[:50]:<52s} ROUTING FAILURE: {str(exc)[:50]}")
            continue
        ok = decision.borough == want_borough
        wrong += not ok
        print(f"{query[:50]:<52s} {str(decision.borough):<10s} "
              f"{str(want_borough):<10s} {','.join(decision.intents):<26s} "
              f"{'yes' if decision.premise_assertion else '-'}"
              f"{'' if ok else '   <-- WRONG SCOPE'}")

    print(f"\n{len(cases) - wrong}/{len(cases)} routed as expected")
    print(f"Decisions logged to "
          f"{ROUTING_LOG.relative_to(cfg.REPO_ROOT).as_posix()}")
    return 1 if wrong else 0


if __name__ == "__main__":
    raise SystemExit(main())
