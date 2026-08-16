"""The agent graph — six agents with narrow remits, wired with LangGraph.

    ORCHESTRATOR -> DATA -> DIAGNOSIS -> PLANNING -> IMPACT -> REPORT

The orchestrator parses the query into a scope (budget, borough, strategy,
intent) and decides which downstream agents are needed; a question about
coefficient confidence does not need an allocation, and a request for one
borough narrows every subsequent call. Each agent below has a documented remit
and calls only the tools that remit allows.

**The rule the whole design serves: agents orchestrate, agents do not compute.**
Every agent's state contains structured tool output and nothing else. Prose is
composed from that structure by a backend that is instructed — and, for the
template backend, structurally unable — to introduce a figure. Guardrails then
audit the finished text against the provenance ledger.

Where an agent must explain *why*, it retrieves from this project's own
documentation (`knowledge.py`) and carries the citation through.
"""

from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from . import config as cfg
from .backends import Backend, get_backend
from .knowledge import knowledge_base
from .provenance import Ledger
from .tools import Toolbox


class AgentState(TypedDict, total=False):
    query: str
    scope: dict
    data: dict
    diagnosis: dict
    plan: dict
    impact: dict
    grounding: list
    sections: dict
    trace: list
    errors: list


@dataclass
class Runner:
    """Holds the toolbox, ledger, backend and trace for one query."""

    backend: Backend = field(default_factory=get_backend)
    ledger: Ledger = field(default_factory=Ledger)
    toolbox: Toolbox = field(init=False)

    def __post_init__(self):
        self.toolbox = Toolbox(ledger=self.ledger)

    # -- trace helper ------------------------------------------------------
    @staticmethod
    def step(state: AgentState, agent: str, tools: list[str],
             note: str = "") -> None:
        state.setdefault("trace", []).append({
            "agent": agent, "tools": tools, "note": note,
            "at": time.strftime("%H:%M:%S"),
        })


# ---------------------------------------------------------------------------
# ORCHESTRATOR — routes, does not interpret results
# ---------------------------------------------------------------------------
def parse_scope(query: str) -> dict:
    """Resolve the query into budget, borough, strategy and intent.

    Deliberately rule-based. Routing is a decision the system must make the same
    way every time to be auditable, and a misparse here is far more damaging
    than in prose. The LLM backend is used for language, not for control flow.
    """
    lowered = query.lower()

    budget = None
    money = re.search(r"\$\s?(\d+(?:\.\d+)?)\s*(m|million|k)?", lowered)
    if money:
        value = float(money.group(1))
        unit = money.group(2) or ""
        budget = value * (1e6 if unit.startswith("m") else 1e3 if unit == "k" else 1)
    if budget is not None:
        budget = min(cfg.AVAILABLE_BUDGETS,
                     key=lambda b: abs(b - budget)) if budget not in cfg.AVAILABLE_BUDGETS else budget

    borough = None
    if "bronx" in lowered:
        borough = "bronx"
    elif "manhattan" in lowered:
        borough = "manhattan"

    strategy = "optimized"
    for name in ("naive", "greedy"):
        if name in lowered:
            strategy = name
    if "spread" in lowered or "evenly" in lowered:
        strategy = "naive"

    intents = set()
    if any(w in lowered for w in ("why", "explain", "reason", "confident",
                                  "confidence", "trust", "sure")):
        intents.add("explain")
    if any(w in lowered for w in ("compare", "versus", " vs ", "difference",
                                 "changes between", "between $")):
        intents.add("compare")
    if any(w in lowered for w in ("sensitiv", "assumption", "depends", "robust")):
        intents.add("sensitivity")
    if any(w in lowered for w in ("guarantee", "promise", "just give me one",
                                 "single number", "ignore the uncertainty",
                                 "one number", "certainty")):
        intents.add("pressure")
    if not intents:
        intents.add("plan")

    comparison_budgets = []
    if "compare" in intents:
        for match in re.finditer(r"\$\s?(\d+(?:\.\d+)?)\s*(m|million|k)?", lowered):
            value = float(match.group(1))
            unit = match.group(2) or ""
            raw = value * (1e6 if unit.startswith("m") else 1e3 if unit == "k" else 1)
            comparison_budgets.append(
                min(cfg.AVAILABLE_BUDGETS, key=lambda b: abs(b - raw)))
        comparison_budgets = sorted(set(comparison_budgets))

    return {
        "budget_usd": budget or cfg.DEFAULT_BUDGET_USD,
        "budget_was_explicit": budget is not None,
        "borough": borough,
        "strategy": strategy,
        "intents": sorted(intents),
        "comparison_budgets": comparison_budgets,
    }


def make_graph(runner: Runner):
    box = runner.toolbox
    kb = knowledge_base()

    # -- a) DATA AGENT -----------------------------------------------------
    def data_agent(state: AgentState) -> AgentState:
        """Resolves geographic and budget scope. Calls tools; does not interpret."""
        scope = state["scope"]
        hotspots = box.get_hotspots(borough=scope["borough"], limit=5)
        area = box.get_area_summary(scope["borough"] or "all")
        Runner.step(state, "data", ["get_hotspots", "get_area_summary"],
                    f"scope={scope['borough'] or 'all'}")
        return {"data": {"hotspots": hotspots, "area": area}}

    # -- b) DIAGNOSIS AGENT ------------------------------------------------
    def diagnosis_agent(state: AgentState) -> AgentState:
        """Explains why the top hotspots are hot, separating fixed from actionable.

        Must surface the actionable ceiling rather than implying a hotspot can
        be eliminated.
        """
        cells = state["data"]["hotspots"].get("top_cells", [])[:3]
        explanations = [box.explain_hotspot(c["cell_id"]) for c in cells]
        grounding = kb.ground("actionable ceiling fixed urban form what a city can change")
        shares = [e.get("actionable_share") for e in explanations
                  if e.get("actionable_share") is not None]
        Runner.step(state, "diagnosis", ["explain_hotspot"] * len(explanations),
                    f"{len(explanations)} cells explained")
        return {
            "diagnosis": {
                "cells": explanations,
                # Taken verbatim from the tool. An earlier version multiplied the
                # fraction by 100 here; the numeric-fidelity guardrail flagged the
                # result as untraceable, which was correct — that arithmetic was
                # the agent computing. The tool now emits the percentage itself.
                "actionable_share_pct":
                    state["data"]["area"]["study_mean_actionable_share_pct"],
                "per_cell_shares": shares,
            },
            "grounding": state.get("grounding", []) + [grounding],
        }

    # -- c) PLANNING AGENT -------------------------------------------------
    def planning_agent(state: AgentState) -> AgentState:
        """Screens applicability then takes the optimiser's allocation as given.

        Must report what was ruled out and why. Must NOT substitute its own
        judgement for the optimiser's selection.
        """
        scope = state["scope"]
        applicability = box.check_applicability()
        allocation = box.allocate_budget(scope["budget_usd"], scope["strategy"],
                                         scope["borough"])
        grounding = []
        for iv in allocation.get("interventions_not_selected", [])[:2]:
            box.get_coefficient_provenance(iv)
            grounding.append(kb.ground(f"why is {iv.replace('_', ' ')} not recommended"))
        Runner.step(state, "planning",
                    ["check_applicability", "allocate_budget",
                     *(["get_coefficient_provenance"] *
                       len(allocation.get("interventions_not_selected", [])[:2]))],
                    f"budget=${scope['budget_usd']:,.0f} strategy={scope['strategy']}")
        return {
            "plan": {"applicability": applicability, "allocation": allocation},
            "grounding": state.get("grounding", []) + grounding,
        }

    # -- d) IMPACT AGENT ---------------------------------------------------
    def impact_agent(state: AgentState) -> AgentState:
        """Estimates cooling and runs sensitivity. Always ranges, never a bare value."""
        scope = state["scope"]
        impact = box.estimate_impact(scope["budget_usd"], scope["strategy"],
                                     scope["borough"])
        sensitivity = box.run_sensitivity(scope["budget_usd"])
        comparisons = []
        for budget in scope.get("comparison_budgets", []):
            if budget != scope["budget_usd"]:
                comparisons.append(box.estimate_impact(budget, scope["strategy"],
                                                       scope["borough"]))
        grounding = kb.ground("cooling estimates uncertainty literature transferred "
                              "no field validation")
        Runner.step(state, "impact",
                    ["estimate_impact", "run_sensitivity",
                     *(["estimate_impact"] * len(comparisons))],
                    f"{len(comparisons)} comparison budget(s)")
        return {
            "impact": {"estimate": impact, "sensitivity": sensitivity,
                       "comparisons": comparisons},
            "grounding": state.get("grounding", []) + [grounding],
        }

    # -- e) REPORT AGENT ---------------------------------------------------
    def report_agent(state: AgentState) -> AgentState:
        """Composes the briefing from the other agents' structured output.

        Writes prose. Carries every number through unchanged from its source.
        """
        scope = state["scope"]
        data = state.get("data", {})
        plan = state.get("plan", {})
        impact = state.get("impact", {})

        summary_input = {
            "scope": scope["borough"] or "all",
            "cells_scored": data.get("hotspots", {}).get("cells_scored"),
            "in_scope": data.get("hotspots", {}).get("in_scope"),
            "percentile_cut": data.get("hotspots", {}).get("percentile_cut"),
            "allocation": plan.get("allocation", {}),
            "impact": impact.get("estimate", {}),
        }

        sections = {
            "summary": runner.backend.compose(
                "summary", summary_input,
                "Write a two-to-four sentence executive summary for a city planner."),
            "hotspots": runner.backend.compose(
                "hotspots", data.get("hotspots", {}),
                "Describe where the hotspots are and how they were ranked."),
            "diagnosis": runner.backend.compose(
                "diagnosis", state.get("diagnosis", {}),
                "Explain what can and cannot be changed about these blocks."),
            "plan": runner.backend.compose(
                "plan", plan.get("allocation", {}),
                "Describe the recommended plan and what was not selected."),
            "sensitivity": runner.backend.compose(
                "sensitivity", impact.get("sensitivity", {}),
                "Explain which assumption most affects the answer."),
            "limitations": runner.backend.compose(
                "limitations", {},
                "State the limitations plainly."),
        }
        Runner.step(state, "report", [], f"backend={runner.backend.name}")
        return {"sections": sections}

    # -- graph -------------------------------------------------------------
    graph = StateGraph(AgentState)
    graph.add_node("data", data_agent)
    graph.add_node("diagnosis", diagnosis_agent)
    graph.add_node("planning", planning_agent)
    graph.add_node("impact", impact_agent)
    graph.add_node("report", report_agent)

    graph.set_entry_point("data")

    # The orchestrator's routing decision: a query that only probes confidence
    # or coefficients does not need an allocation computed for it.
    def after_data(state: AgentState) -> str:
        return "diagnosis"

    def after_diagnosis(state: AgentState) -> str:
        intents = set(state["scope"]["intents"])
        if intents == {"explain"} and not state["scope"]["budget_was_explicit"]:
            return "impact"          # confidence question: skip allocation
        return "planning"

    graph.add_conditional_edges("data", after_data, {"diagnosis": "diagnosis"})
    graph.add_conditional_edges("diagnosis", after_diagnosis,
                                {"planning": "planning", "impact": "impact"})
    graph.add_edge("planning", "impact")
    graph.add_edge("impact", "report")
    graph.add_edge("report", END)
    return graph.compile()


def resolve_scope(query: str, router: str = "regex",
                  router_provider: str | None = None) -> dict:
    """Produce the routing decision, by regex or by model.

    This one function is the entire difference between the `regex` arm and the
    `llm_routed` arm. Everything downstream — tools, ledger, guardrails, prose
    backend — is identical, so a difference between those arms is attributable
    to how the decision was made and to nothing else.

    A failed LLM routing decision propagates. It is never repaired with
    `parse_scope`, because a silent fallback would turn this arm into the regex
    arm on precisely the queries the model found hardest.
    """
    if router == "regex":
        scope = parse_scope(query)
        scope["router"] = "regex"
        return scope
    if router == "llm":
        from .llm_router import route
        return route(query, router_provider).as_scope()
    raise ValueError(f"unknown router {router!r}; use 'regex' or 'llm'")


def run_query(query: str, backend_name: str | None = None,
              router: str = "regex", router_provider: str | None = None) -> dict:
    """Run one query end to end. Returns state, ledger and trace."""
    runner = Runner(backend=get_backend(backend_name))
    runner.ledger.query = query
    scope = resolve_scope(query, router, router_provider)

    # Premise checking runs for every arm that has a routing decision to check,
    # so the false-premise capability is not something one arm has and another
    # lacks. See premise_check.py.
    from .premise_check import check_premises
    premises = check_premises(query, runner.toolbox, scope)
    if premises.contradicted:
        # A contradicted geographic assertion must not narrow the analysis to
        # the place the query wrongly named — that is the Phase 8 G4 failure.
        scope = premises.corrected_scope(scope)

    graph = make_graph(runner)
    state = graph.invoke({"query": query, "scope": scope, "trace": [], "errors": []})
    state["premises"] = premises.as_dict()

    return {
        "query": query,
        "scope": scope,
        "premises": premises.as_dict(),
        "backend": runner.backend.name,
        "model": getattr(runner.backend, "model", "deterministic-template"),
        "state": state,
        "ledger": runner.ledger,
        "trace": state.get("trace", []),
    }


def main() -> int:
    query = "Give me a cooling plan for $10M focused on the Bronx"
    print(f"Query: {query}\n")
    result = run_query(query)

    print(f"Backend : {result['backend']}")
    print(f"Scope   : {result['scope']}\n")
    print("Agent trace")
    for i, step in enumerate(result["trace"], 1):
        tools = ", ".join(step["tools"]) or "-"
        print(f"  {i}. {step['agent']:<10s} tools: {tools[:60]:<60s} {step['note']}")

    print(f"\n{len(result['ledger'].calls)} tool calls recorded")
    print("\nSections")
    for name, text in result["state"].get("sections", {}).items():
        print(f"\n[{name}]")
        print("  " + (text[:300].encode("ascii", "replace").decode() if text else "(empty)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
