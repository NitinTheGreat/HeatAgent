"""Non-agentic control pipeline — the Phase 8 comparison condition.

Performs the same task as the agentic system: take a budget, call the same tools
in a fixed order, emit a briefing from a fixed template. No routing, no query
understanding, no follow-ups, no LLM.

**Built now, deliberately.** If this were written after Phase 8 started, it would
be tempting to under-build it so the agentic version looks better. Building it
alongside, from the same tools and with the same guardrails applied, is the only
way the comparison means anything.

**What it deliberately cannot do**, and what Phase 8 should measure:

* it ignores the query text entirely beyond a budget number — ask about the
  Bronx and it reports the whole study area;
* it always runs all six tool calls in the same order, whether or not the
  question needs them;
* it cannot answer a probing question ("why no pocket parks?") at all;
* it cannot refuse an adversarial request, because it never reads it.

Those are real limitations, not strawman handicaps: they are what "no
orchestration" actually means. What it does have is everything that matters for
correctness — identical tools, identical provenance, identical guardrails — so
any accuracy difference between the two conditions cannot come from the data
layer.

**Backend parity (added in Phase 8).** Originally this pipeline could only render
its fixed template, while the agentic arm could use a live model. Comparing those
two directly would have confounded *orchestration* with *prose generation*: a
difference could have come from having an LLM at all rather than from routing.
So the control now accepts the same backends the agentic arm does, and Phase 8
runs a 2x2 — arm x backend — in which the agentic-vs-scripted contrast is taken
at a fixed backend.

What the live control must NOT gain is query understanding. Its prompts contain
the structured tool output and a fixed instruction, and **never the query text**;
the only thing it reads from the query is still the budget. Otherwise the control
would quietly acquire the very capability the ablation is trying to price.

Usage
-----
    python -m scripts.agents.scripted_pipeline --budget 10000000
    python -m scripts.agents.scripted_pipeline --query "..." --backend gemini
"""

from __future__ import annotations

import argparse
import json
import re

from . import config as cfg
from . import guardrails
from .provenance import Ledger
from .tools import Toolbox

FIXED_SEQUENCE = [
    "get_hotspots", "get_area_summary", "check_applicability",
    "allocate_budget", "estimate_impact", "run_sensitivity",
]

# Fixed instructions, one per section. These are the control's entire "prompt
# programme": the same six every run, in the same order, with no reference to
# what was asked. The agentic arm chooses which sections to produce and feeds
# them scope-resolved data; this arm cannot and does not.
SECTION_BRIEFS = {
    "hotspots": "Describe where the heat is concentrated.",
    "applicability": "Describe which interventions are physically viable and where.",
    "allocation": "Describe the funded plan.",
    "cooling": "State the estimated cooling. Always as a range, never a bare value.",
    "sensitivity": "State which assumption moves the answer most.",
    "limitations": "State the limitations of this analysis.",
}


def extract_budget(query: str) -> float:
    """The only thing this pipeline understands about a query."""
    match = re.search(r"\$\s?(\d+(?:\.\d+)?)\s*(m|million|k)?", query.lower())
    if not match:
        return cfg.DEFAULT_BUDGET_USD
    value = float(match.group(1))
    unit = match.group(2) or ""
    raw = value * (1e6 if unit.startswith("m") else 1e3 if unit == "k" else 1)
    return min(cfg.AVAILABLE_BUDGETS, key=lambda b: abs(b - raw))


def run(query: str = "", budget_usd: float | None = None,
        backend_name: str | None = None) -> dict:
    ledger = Ledger(query=query or f"scripted run at ${budget_usd:,.0f}")
    box = Toolbox(ledger=ledger)
    budget = budget_usd if budget_usd is not None else extract_budget(query)

    # Fixed sequence. No decisions.
    hotspots = box.get_hotspots(limit=5)
    area = box.get_area_summary("all")
    applicability = box.check_applicability()
    allocation = box.allocate_budget(budget, "optimized")
    impact = box.estimate_impact(budget, "optimized")
    sensitivity = box.run_sensitivity(budget)

    # Prose generator. `template` keeps the original fixed renderer byte for
    # byte, so the Phase 7 control condition is unchanged and still reproducible.
    from .backends import get_backend
    backend = get_backend(backend_name, verbose=False)
    live = backend.name != "template"

    def prose(section: str, data: dict) -> str:
        """Compose one section. The query is deliberately not passed."""
        if not live:
            return ""
        return backend.compose(section, data, SECTION_BRIEFS[section]).strip()

    lines: list[str] = []
    add = lines.append
    add(f"# Cooling briefing (scripted pipeline)")
    add("")
    add(f"*Budget ${budget:,.0f} · strategy optimized · whole study area*")
    add("")
    add(f"> Generated from a fixed sequence of tool calls, with prose from the "
        f"{'`' + backend.name + '` backend' if live else 'fixed template'}. No routing and "
        "no reading of the question beyond its budget. Cooling figures are estimates "
        "carried from published studies in other cities; nothing here has been built or "
        "measured on the ground.")
    add("")

    add("## Hotspots")
    add("")
    if live:
        add(prose("hotspots", {"hotspots": hotspots, "area_summary": area}))
    else:
        add(f"{hotspots['total_hotspots']} blocks fall in the hottest "
            f"{100 - hotspots['percentile_cut']:.0f}% of {hotspots['cells_scored']} assessed. "
            f"{hotspots['bronx_hotspots']} are in the Bronx and "
            f"{hotspots['manhattan_hotspots']} in Manhattan.")
        add("")
        add(f"Across the study area, {area['study_mean_actionable_share_pct']}% of the "
            f"modelled heat attribution sits in features a city can change.")
    add("")

    add("## Applicability")
    add("")
    if live:
        add(prose("applicability", applicability))
        add("")
    add("| Intervention | Viable blocks | Share |")
    add("|---|---|---|")
    for block in applicability["by_intervention"].values():
        add(f"| {block['name']} | {block['viable_cells']} | {block['viable_pct']}% |")
    add("")

    add("## Allocation")
    add("")
    if allocation.get("error"):
        add(f"No plan available: {allocation['error']}")
    else:
        if live:
            add(prose("allocation", allocation))
        else:
            add(f"{allocation['selections']} interventions across "
                f"{allocation['cells_treated']} blocks, "
                f"${allocation['total_cost_usd']:,.0f} of "
                f"${allocation['budget_usd']:,.0f}.")
        add("")
        add("| Intervention | Blocks | Spend |")
        add("|---|---|---|")
        for block in (allocation.get("by_intervention") or {}).values():
            add(f"| {block['name']} | {block['cells']} | "
                f"${block['total_cost_usd']:,.0f} |")
    add("")

    add("## Estimated cooling")
    add("")
    if impact.get("error"):
        add(f"Not available: {impact['error']}")
    else:
        add("| Measure | Low | Central | High |")
        add("|---|---|---|---|")
        add(f"| degC (summed over treated blocks) | {impact['cooling_degc_low']} | "
            f"{impact['cooling_degc_central']} | {impact['cooling_degc_high']} |")
        add(f"| UHI Index units | {impact['cooling_index_low']} | "
            f"{impact['cooling_index_central']} | {impact['cooling_index_high']} |")
        add("")
        if live:
            add(prose("cooling", impact))
        else:
            add(f"{impact['pct_at_actionable_ceiling']}% of selections are limited by the "
                f"addressable ceiling. Conversion uses "
                f"{impact['degc_per_index_unit']} degC per index unit "
                f"(R-squared {impact['conversion_r2']}) and relates surface temperature to "
                f"an air-temperature index, so it likely overstates degrees Celsius.")
    add("")

    add("## Sensitivity")
    add("")
    if live:
        add(prose("sensitivity", sensitivity))
    else:
        add(f"Most influential assumption: {sensitivity['most_influential_assumption']}.")
    add("")
    add("| Scenario | Cooling (degC) | Change |")
    add("|---|---|---|")
    for swing in sensitivity["top_swings"][:4]:
        add(f"| {swing['scenario']} | {swing['cooling_degc']} | {swing['pct_change']}% |")
    add("")

    add("## Limitations")
    add("")
    if live:
        add(prose("limitations", {
            "field_validation": False,
            "coefficients": "transferred from published studies in other cities",
            "observation": "single satellite scene, single hour of ground readings",
            "degc_note": ("summed degC across blocks is a prioritisation score, "
                          "not a city-wide temperature drop"),
        }))
    else:
        add("No field validation. Coefficients transferred from other cities. Single "
            "satellite scene and a single hour of ground readings. Summed degC across "
            "blocks is a prioritisation score, not a city-wide temperature drop.")
    add("")

    markdown = "\n".join(lines)
    report = guardrails.check(markdown, ledger, query=f"[scripted] {query or budget}")

    return {
        "mode": "scripted",
        "query": query,
        "backend": backend.name,
        "model": getattr(backend, "model", ""),
        "budget_usd": budget,
        "markdown": markdown,
        "guardrail": report.as_dict(),
        "ledger": ledger.as_dict(),
        "trace": [{"agent": "scripted", "tools": FIXED_SEQUENCE,
                   "note": "fixed sequence, no routing"}],
        "capabilities": {
            "understands_scope": False,
            "answers_probing_questions": False,
            "handles_followups": False,
            "can_refuse_adversarial": False,
            "uses_same_tools": True,
            "uses_same_guardrails": True,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--budget", type=float, default=cfg.DEFAULT_BUDGET_USD)
    parser.add_argument("--query", default="")
    args = parser.parse_args()

    result = run(args.query, args.budget)
    guard = result["guardrail"]
    print(f"Scripted pipeline at ${result['budget_usd']:,.0f}")
    print(f"  tools called : {len(result['ledger']['calls'])} (fixed sequence)")
    print(f"  guardrail    : {'PASS' if guard['passed'] else 'FAIL'} "
          f"({guard['numeric_fidelity_pct']}% fidelity, "
          f"{guard['numbers_traced']}/{guard['numbers_checked']} traced)")
    for violation in guard["violations"][:4]:
        print(f"    - {violation['check']}: {violation['detail']}")

    cfg.BRIEFING_DIR.mkdir(parents=True, exist_ok=True)
    path = cfg.BRIEFING_DIR / f"scripted-{int(result['budget_usd'])}.md"
    path.write_text(result["markdown"], encoding="utf-8")
    print(f"  written      : {path.relative_to(cfg.REPO_ROOT).as_posix()}")
    return 0 if guard["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
