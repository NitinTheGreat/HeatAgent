"""Pluggable prose backends. Neither one is ever allowed to produce a number.

The agentic layer composes prose from structured tool output. Two backends
implement the same interface:

* **TemplateBackend** — deterministic, no API key, no network. Renders prose from
  the structured data by formatting it. This is the default, and it makes the
  entire graph — routing, tools, provenance, retrieval, guardrails — runnable
  and testable offline.
* **AnthropicBackend** — activates when `ANTHROPIC_API_KEY` is set. The model
  receives *only* the structured tool output and a hard instruction never to
  introduce a figure, and its output is audited by the same guardrails.

**Why the template backend is not a cop-out.** The research claim of this phase
is that orchestration is separable from computation and that provenance can be
enforced structurally. That claim is testable without a language model, because
the guardrails audit text against the ledger regardless of who wrote the text.
An LLM backend changes the fluency of the prose and the flexibility of routing;
it does not change — and must not change — which numbers are permitted to exist.

The honest limitation, stated in the report: in this environment no API key was
available, so the Anthropic path is implemented but has not been exercised
against a live model.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass

from . import config as cfg

SYSTEM_PROMPT = """You write short planner-facing briefings for an urban heat analysis system.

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


class AnthropicBackend(Backend):
    """LLM prose over structured data. Never sees a path to inventing numbers."""

    def __init__(self, model: str = cfg.ANTHROPIC_MODEL):
        super().__init__(name="anthropic")
        self.model = model
        self._client = None

    def client(self):
        if self._client is None:
            import anthropic
            self._client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        return self._client

    def compose(self, section: str, data: dict, instruction: str) -> str:
        message = self.client().messages.create(
            model=self.model,
            max_tokens=cfg.LLM_MAX_TOKENS,
            temperature=cfg.LLM_TEMPERATURE,
            system=SYSTEM_PROMPT,
            messages=[{
                "role": "user",
                "content": (
                    f"{instruction}\n\nStructured data (the ONLY permitted source of "
                    f"numbers):\n```json\n{json.dumps(data, indent=2, default=str)}\n```"
                ),
            }],
        )
        return "".join(block.text for block in message.content
                       if getattr(block, "type", "") == "text").strip()


def get_backend(name: str | None = None) -> Backend:
    chosen = name or cfg.resolve_backend()
    if chosen == "anthropic":
        try:
            return AnthropicBackend()
        except Exception:
            # No key, no network, no anthropic package: fall back rather than
            # fail, and let the caller report which backend actually ran.
            return TemplateBackend()
    return TemplateBackend()
