"""Pluggable prose backends. Neither one is ever allowed to produce a number.

The agentic layer composes prose from structured tool output. Two backends
implement the same interface:

* **TemplateBackend** — deterministic, no API key, no network. Renders prose from
  the structured data by formatting it. It is the Phase 8 control condition, and
  it makes the entire graph — routing, tools, provenance, retrieval, guardrails —
  runnable and testable offline.
* **LiveBackend** — provider-agnostic. Holds an `LLMProvider` (claude / gemini /
  kimi) and never learns which. The model receives *only* structured tool output
  under a system prompt forbidding invented figures, and its output is audited by
  the same guardrails against the same ledger.

**Neither backend is trusted; both are checked.** Phase 7.1's live validation
found that trust would have been misplaced: on the un-hardened prompt, one
provider failed numeric fidelity on 20 of 20 queries, not by inventing numbers
outright but by *transforming* real ones — doing arithmetic, converting
fractions to percentages, rescaling dollars to millions, stripping the sign off
a longitude. The template backend cannot do any of that because it cannot
generate; a live model does it readily unless told not to, and does it anyway
sometimes. See `HARDENING` below and docs/PHASE7_1_REPORT.md.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass

from . import config as cfg

# Toggle so the pre-hardening baseline stays reproducible.
HARDENING_ENABLED = os.environ.get("HEATAGENT_PROMPT_HARDENING", "1") != "0"

BASE_SYSTEM_PROMPT = """You write short planner-facing briefings for an urban heat analysis system.

ABSOLUTE RULES — these are not style preferences:
1. You may ONLY use numbers that appear verbatim in the structured data given to you.
   Never compute, estimate, adjust, round differently, sum, or infer any figure.
2. Every cooling figure must be stated as a range. Never give a bare central value.
3. Never claim field validation, never promise a realised outcome, never say a
   hotspot will be eliminated or solved. This system prioritises; it does not predict
   what deployment would achieve.
4. Never justify a cool-roof recommendation by reasoning from measured albedo or
   reflectivity — that feature is confounded by building shadow in this project.
5. If the data does not support a claim, say so plainly instead of filling the gap.

Write plainly, for a city planner with no remote-sensing background. Be concise."""

# --------------------------------------------------------------------------
# Prompt hardening (Phase 7.1)
# --------------------------------------------------------------------------
# Added AFTER the baseline validation run, in response to measured failures, not
# in anticipation of them. The baseline (docs/agent_runs/live_validation.json) is
# preserved and both rates are reported.
#
# What the baseline showed, on Claude specifically: 20 of 20 queries failed
# numeric fidelity. The failures were not random invention — they were
# systematic *transformations* of real values:
#   - arithmetic:        "$386,000 unallocated" = budget minus spend
#   - unit conversion:   "0.2019 (20.19%)"
#   - rescaling:         "$9.61 million" from 9,614,078
#   - sign/format:       "73.92858 W" from -73.92858
#   - computed ranges:   "76-87% of each block's heat"
# Each clause below targets one observed class. Applied identically to every
# provider so the cross-provider comparison stays fair.
HARDENING = """

NUMBER HANDLING — the most common way this task is failed:
- Copy every number EXACTLY as it appears in the JSON. Same digits, same sign,
  same decimal places. "-73.92858" is written "-73.92858", never "73.92858 W".
- Do NOT convert units or scales. A value of 0.2019 is written "0.2019", never
  "20.19%". A value of 9614078 is written "9,614,078", never "$9.61 million".
- Do NOT do arithmetic. No subtraction, no totals, no differences, no averages,
  no percentages, no "leaving X unallocated", no min-max ranges you assemble
  yourself. If a figure is not in the JSON, it does not go in the briefing.
- Do NOT infer place names, neighbourhoods or landmarks from coordinates. Say
  "the Bronx" or "Manhattan" only if the JSON says so.
- If you want to express something the JSON does not contain, describe it in
  words with no number attached."""

SYSTEM_PROMPT = BASE_SYSTEM_PROMPT + (HARDENING if HARDENING_ENABLED else "")



@dataclass
class Backend:
    name: str

    def compose(self, section: str, data: dict, instruction: str) -> str:
        raise NotImplementedError


class TemplateBackend(Backend):
    """Deterministic renderer. Cannot hallucinate because it cannot generate."""

    def __init__(self):
        super().__init__(name="template")

    def compose(self, section: str, data: dict, instruction: str) -> str:
        renderer = getattr(self, f"_{section}", None)
        if renderer is None:
            return ""
        return renderer(data)

    # -- section renderers -------------------------------------------------
    def _summary(self, d: dict) -> str:
        scope = d.get("scope", "all")
        where = "across the Bronx and Manhattan" if scope == "all" else f"in the {scope.title()}"
        impact = d.get("impact", {})
        allocation = d.get("allocation", {})
        parts = [
            f"Of {d.get('cells_scored')} city blocks assessed {where}, "
            f"{d.get('in_scope')} fall in the hottest "
            f"{100 - d.get('percentile_cut', 90):.0f}% and are treated as hotspots."
        ]
        if allocation.get("cells_treated"):
            parts.append(
                f"A budget of ${allocation.get('budget_usd', 0):,.0f} funds "
                f"{allocation.get('selections')} interventions across "
                f"{allocation.get('cells_treated')} of them, spending "
                f"${allocation.get('total_cost_usd', 0):,.0f}."
            )
        if impact.get("cooling_degc_central") is not None:
            parts.append(
                f"Estimated cooling is {impact['cooling_degc_low']} to "
                f"{impact['cooling_degc_high']} degC summed across treated blocks "
                f"(central estimate {impact['cooling_degc_central']}), equivalently "
                f"{impact['cooling_index_low']} to {impact['cooling_index_high']} "
                f"UHI Index units. These are estimates carried from published studies "
                f"in other cities, not measurements taken here."
            )
        return " ".join(parts)

    def _hotspots(self, d: dict) -> str:
        return (
            f"The hottest blocks are concentrated in one borough: "
            f"{d.get('bronx_hotspots')} of the {d.get('total_hotspots')} hotspots are in "
            f"the Bronx and {d.get('manhattan_hotspots')} are in Manhattan. "
            f"Blocks are ranked against each other by percentile rather than against a "
            f"fixed temperature, because the model orders places more reliably than it "
            f"pins down absolute values."
        )

    def _diagnosis(self, d: dict) -> str:
        share = d.get("actionable_share_pct")
        return (
            f"Across these hotspots, about {share}% of what the model attributes their "
            f"heat to is something a city can change - vegetation and surface cover. The "
            f"rest is fixed urban form: building height, elevation, distance to water. "
            f"No amount of spending moves that part, so every estimate below should be "
            f"read against that ceiling rather than against eliminating the heat."
        )

    def _plan(self, d: dict) -> str:
        lines = []
        for iv, block in (d.get("by_intervention") or {}).items():
            lines.append(f"{block['name']}: {block['selections']} selections across "
                         f"{block['cells']} blocks, ${block['total_cost_usd']:,.0f}")
        body = "; ".join(lines) if lines else "no interventions selected"
        excluded = d.get("interventions_not_selected") or []
        tail = ""
        if excluded:
            tail = (f" Not selected at this budget: {', '.join(excluded)}. "
                    f"That is the optimiser's choice on cost-effectiveness, not a "
                    f"judgement that these are unsuitable.")
        return f"The plan is {body}.{tail}"

    def _sensitivity(self, d: dict) -> str:
        stable = ("The dominant intervention stays the same across every scenario tested."
                  if d.get("dominant_intervention_stable")
                  else "The dominant intervention changes between scenarios, so the plan "
                       "is not robust to every assumption.")
        return (
            f"The assumption that moves the answer most is "
            f"{d.get('most_influential_assumption')}. {stable} "
            f"That is the figure most worth checking against local data before "
            f"committing money."
        )

    def _limitations(self, d: dict) -> str:
        return (
            "Nothing in this analysis has been built or measured on the ground. Cooling "
            "figures come from studies in other cities and are carried across with their "
            "full disagreement. The conversion to degrees Celsius approximates air "
            "temperature from satellite surface temperature and is likely to overstate "
            "it. The underlying readings are one hour of one afternoon."
        )

    def _answer(self, d: dict) -> str:
        return d.get("text", "")


class LiveBackend(Backend):
    """Prose from a live model, over structured data only.

    Provider-agnostic: it holds an `LLMProvider` and never learns which one.
    The model receives the section's structured data and an instruction, under a
    system prompt forbidding invented figures — and its output is audited by the
    same guardrails as the template backend's, against the same ledger.
    """

    def __init__(self, provider):
        super().__init__(name=provider.name)
        self.provider = provider
        self.model = provider.model

    def compose(self, section: str, data: dict, instruction: str) -> str:
        return self.provider.generate(
            SYSTEM_PROMPT,
            f"{instruction}\n\nStructured data (the ONLY permitted source of "
            f"numbers):\n```json\n{json.dumps(data, indent=2, default=str)}\n```",
            tag=f"compose:{section}",
            max_tokens=cfg.LLM_MAX_TOKENS,
            temperature=cfg.LLM_TEMPERATURE,
        )


def get_backend(name: str | None = None, verbose: bool = False) -> Backend:
    """Resolve the configured provider into a prose backend.

    A missing key raises rather than silently degrading to template — see
    llm_provider. The only way to get the template backend is to ask for it.
    """
    from .llm_provider import get_provider

    provider = get_provider(override=name, verbose=verbose)
    if provider.name == "template":
        return TemplateBackend()
    return LiveBackend(provider)
