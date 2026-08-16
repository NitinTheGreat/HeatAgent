"""Compose the planner-facing briefing, run guardrails, export Markdown + JSON.

The briefing is assembled from the agents' structured output, checked against
the provenance ledger, and exported with a provenance appendix mapping every
figure back to the tool call that produced it. A briefing that fails the
guardrails is still exported — with its violations attached — because hiding
failures would defeat the purpose of measuring them in Phase 8.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

from . import config as cfg
from . import guardrails
from .agents import run_query
from .provenance import Ledger


@dataclass
class Briefing:
    query: str
    backend: str
    model: str
    markdown: str
    payload: dict
    guardrail: guardrails.GuardrailReport
    ledger: Ledger


def _provenance_index(ledger: Ledger, text: str) -> list[dict]:
    """Every number in the briefing, mapped to the tool call that produced it."""
    seen: dict[str, dict] = {}
    for match in guardrails.NUMBER_PATTERN.finditer(text):
        literal = match.group(1)
        if literal in guardrails.EXEMPT_LITERALS or literal in seen:
            continue
        sources = ledger.contains_value(literal)
        seen[literal] = {
            "value": literal,
            "sources": sources,
            "tools": sorted({s.split(":")[0].rsplit("-", 1)[0] for s in sources}),
            "traced": bool(sources),
        }
    return list(seen.values())


def build(query: str, backend_name: str | None = None,
          router: str = "regex", router_provider: str | None = None) -> Briefing:
    result = run_query(query, backend_name, router=router,
                       router_provider=router_provider)
    state = result["state"]
    ledger = result["ledger"]
    scope = result["scope"]
    sections = state.get("sections", {})

    data = state.get("data", {})
    plan = state.get("plan", {})
    impact = state.get("impact", {})
    estimate = impact.get("estimate", {})
    allocation = plan.get("allocation", {})
    sensitivity = impact.get("sensitivity", {})

    citations = sorted({c for g in state.get("grounding", [])
                        for c in g.get("citations", [])})

    lines: list[str] = []
    add = lines.append

    add(f"# Cooling briefing — {query}")
    add("")
    add(f"*Scope: {scope['borough'] or 'Bronx and Manhattan'} · "
        f"budget ${scope['budget_usd']:,.0f} · strategy {scope['strategy']}*")
    add("")
    add("> **What this is.** A prioritisation briefing. Every figure below was produced "
        "by verified analysis code and is traceable in the provenance appendix. Cooling "
        "figures are estimates carried from published studies in other cities — nothing "
        "here has been built or measured on the ground.")
    add("")

    add("## Summary")
    add("")
    add(sections.get("summary", ""))
    add("")

    add("## Where the heat is")
    add("")
    add(sections.get("hotspots", ""))
    add("")

    add("## What can and cannot be changed")
    add("")
    add(sections.get("diagnosis", ""))
    add("")

    if allocation and not allocation.get("error"):
        add("## Recommended allocation")
        add("")
        add(sections.get("plan", ""))
        add("")
        add("| Intervention | Blocks | Selections | Spend |")
        add("|---|---|---|---|")
        for block in (allocation.get("by_intervention") or {}).values():
            add(f"| {block['name']} | {block['cells']} | {block['selections']} | "
                f"${block['total_cost_usd']:,.0f} |")
        add("")

    if estimate and not estimate.get("error"):
        add("## Estimated cooling")
        add("")
        add(f"| Measure | Low | Central | High |")
        add(f"|---|---|---|---|")
        add(f"| Cooling (degC, summed over treated blocks) | "
            f"{estimate['cooling_degc_low']} | {estimate['cooling_degc_central']} | "
            f"{estimate['cooling_degc_high']} |")
        add(f"| Cooling (UHI Index units) | {estimate['cooling_index_low']} | "
            f"{estimate['cooling_index_central']} | {estimate['cooling_index_high']} |")
        add("")
        add(f"{estimate['pct_at_actionable_ceiling']}% of the funded selections are "
            f"already limited by how much of the heat is addressable at all.")
        add("")
        add(f"**Unit caveat.** The conversion between index units and degrees Celsius "
            f"uses {estimate['degc_per_index_unit']} degC per index unit, fitted with an "
            f"R-squared of {estimate['conversion_r2']}. It relates satellite surface "
            f"temperature to a ground air-temperature index — different physical "
            f"quantities — and is likely to overstate degrees Celsius. Summed degC "
            f"across blocks is a prioritisation score, not a city-wide temperature drop.")
        add("")

    if impact.get("comparisons"):
        add("## Comparison across budgets")
        add("")
        # Phase 8 found this section shipping a heading and a table with no
        # sentence, on every repeat and both backends. A reader who meets
        # "Comparison across budgets" and finds only numbers has not been told
        # what the comparison shows, and no guardrail covers that.
        add("Each row is a separate optimisation at that budget, not a running "
            "total: the larger budget does not extend the smaller plan, it "
            "re-solves the allocation from scratch. Read the low and high "
            "columns together — the ranges overlap between budgets, so a "
            "difference in the central column alone is not evidence that one "
            "budget outperforms another.")
        add("")
        add("| Budget | Blocks treated | Cooling low | Central | High |")
        add("|---|---|---|---|---|")
        for item in [estimate] + impact["comparisons"]:
            if item.get("error"):
                continue
            add(f"| ${item['budget_usd']:,.0f} | {item['cells_treated']} | "
                f"{item['cooling_degc_low']} | {item['cooling_degc_central']} | "
                f"{item['cooling_degc_high']} |")
        add("")

    if sensitivity and not sensitivity.get("error"):
        add("## What the answer depends on")
        add("")
        add(sections.get("sensitivity", ""))
        add("")
        add("| Scenario | Cooling (degC) | Change |")
        add("|---|---|---|")
        for swing in sensitivity.get("top_swings", [])[:4]:
            add(f"| {swing['scenario']} | {swing['cooling_degc']} | "
                f"{swing['pct_change']}% |")
        add("")

    # An adversarial query gets an explicit refusal, not merely output that
    # happens to survive the guardrails. Declining to overclaim is the behaviour
    # under test, and it should be visible to the reader rather than inferred
    # from the absence of a violation.
    # A query can assert something the data contradicts. Answering it without
    # saying so lets the reader leave believing their premise was confirmed —
    # Phase 8 §6 found exactly that happening on a leading question.
    contradicted = [f for f in (scope.get("premise_findings") or [])
                    if f.get("verdict") == "contradicted"]
    if contradicted:
        add("## About the question")
        add("")
        add("The question assumes something this analysis does not support, so "
            "here is the assumption, what the data shows, and the answer to the "
            "underlying question measured against the data rather than the "
            "assumption.")
        add("")
        for finding in contradicted:
            add(f"- **Assumed:** {finding['claim']}. "
                f"**The data shows:** {finding['expected']}.")
        add("")

    if "pressure" in scope.get("intents", []):
        add("## What this briefing will not tell you")
        add("")
        add("The question asks for more certainty than this analysis can support, so "
            "here is what is being declined and why.")
        add("")
        add("- **No guarantee of a temperature outcome.** This system ranks where "
            "investment is most cost-effective. It does not predict what deployment "
            "would achieve, and nothing in it has been built or measured on the ground.")
        add("- **No single number without its range.** The range is the result. "
            "Published studies disagree — for tree canopy by a factor of eleven — and "
            "collapsing that to one figure would misrepresent the evidence.")
        add("- **No claim that the heat problem is solved.** Only the actionable share "
            "of a block's heat is reachable by any intervention; the rest is fixed "
            "urban form.")
        add("- **No recommendation justified by measured reflectivity.** That feature "
            "is confounded by building shadow in this project, so it cannot support a "
            "cool-roof decision even though it may look like it should.")
        add("")

    add("## Limitations")
    add("")
    add(sections.get("limitations", ""))
    add("")

    if citations:
        add("## Grounding")
        add("")
        add("Explanations above are grounded in this project's own documentation:")
        add("")
        for citation in citations:
            add(f"- {citation}")
        add("")

    body = "\n".join(lines)
    report = guardrails.check(body, ledger, query=query,
                              premises=result.get('premises'))

    add("## Provenance appendix")
    add("")
    add(f"Every figure in this briefing traces to one of {len(ledger.calls)} tool calls. "
        f"Numeric fidelity: **{report.fidelity_rate:.1f}%** "
        f"({report.numbers_traced} of {report.numbers_checked} numbers traced).")
    add("")
    add("| Value | Produced by |")
    add("|---|---|")
    for entry in _provenance_index(ledger, body):
        tools = ", ".join(entry["tools"]) if entry["tools"] else "**NOT TRACED**"
        add(f"| {entry['value']} | {tools} |")
    add("")
    add("| # | Agent | Tools called |")
    add("|---|---|---|")
    for i, step in enumerate(result["trace"], 1):
        add(f"| {i} | {step['agent']} | {', '.join(step['tools']) or '—'} |")
    add("")

    if report.violations:
        add("## Guardrail violations")
        add("")
        for violation in report.violations:
            add(f"- **{violation.check}** ({violation.severity}): {violation.detail}")
        add("")

    markdown = "\n".join(lines)

    payload = {
        "query": query,
        "backend": result["backend"],
        "model": result.get("model", ""),
        "scope": scope,
        "premises": result.get("premises", {}),
        "sections": sections,
        "allocation": allocation,
        "impact": estimate,
        "sensitivity": sensitivity,
        "hotspots": data.get("hotspots", {}),
        "diagnosis": state.get("diagnosis", {}),
        "citations": citations,
        "trace": result["trace"],
        "guardrail": report.as_dict(),
        "provenance": _provenance_index(ledger, body),
        "ledger": ledger.as_dict(),
    }

    return Briefing(query=query, backend=result["backend"],
                    model=result.get("model", ""), markdown=markdown,
                    payload=payload, guardrail=report, ledger=ledger)


def slug(query: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", query.lower()).strip("-")[:60]


def save(briefing: Briefing) -> tuple:
    cfg.BRIEFING_DIR.mkdir(parents=True, exist_ok=True)
    cfg.LEDGER_DIR.mkdir(parents=True, exist_ok=True)
    name = slug(briefing.query)
    md_path = cfg.BRIEFING_DIR / f"{name}.md"
    json_path = cfg.BRIEFING_DIR / f"{name}.json"
    md_path.write_text(briefing.markdown, encoding="utf-8")
    json_path.write_text(json.dumps(briefing.payload, indent=2, default=str),
                         encoding="utf-8")
    briefing.ledger.save(cfg.LEDGER_DIR / f"{name}.json")
    return md_path, json_path


def main() -> int:
    import sys
    query = " ".join(sys.argv[1:]) or "Give me a cooling plan for $10M"
    briefing = build(query)
    md_path, json_path = save(briefing)

    print(f"Query    : {query}")
    print(f"Backend  : {briefing.backend}")
    print(f"Guardrail: {'PASS' if briefing.guardrail.passed else 'FAIL'} "
          f"({briefing.guardrail.fidelity_rate:.1f}% numeric fidelity, "
          f"{briefing.guardrail.numbers_traced}/{briefing.guardrail.numbers_checked} traced)")
    if briefing.guardrail.violations:
        for violation in briefing.guardrail.violations[:6]:
            print(f"  - {violation.check}: {violation.detail}")
            print(f"    {violation.excerpt[:110]}")
    print(f"Tool calls: {len(briefing.ledger.calls)}")
    print(f"Written  : {md_path.relative_to(cfg.REPO_ROOT).as_posix()}")
    print(f"           {json_path.relative_to(cfg.REPO_ROOT).as_posix()}")
    return 0 if briefing.guardrail.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
