"""Which assumption actually decides the answer?

Two families of scenario at a fixed $10M budget:

**Coefficient sensitivity** — rebuild and re-solve using all-low, central, and
all-high literature coefficients, and check whether the *composition* of the
selected plan is stable, not just its headline total. A plan that reshuffles
under a coefficient swap is a plan whose recommendation is really a statement
about the literature.

**Cost sensitivity** — Phase 5 flagged that the cool-roof cost spans 9x
($0.50-$4.50/sq ft) and the pocket-park cost is an outright assumption. Each cost
is moved to its low and high end in turn, one at a time, so the effect is
attributable.

The tornado plot ranks every scenario by how far it moves the outcome from the
central case. The assumption at the top is the one most worth spending money to
measure locally.

Usage
-----
    python -m scripts.impact.sensitivity
"""

from __future__ import annotations

import copy
import json

import numpy as np
import pandas as pd

from ..recommend import config as rcfg
from ..recommend import interventions as IV
from ..recommend import optimize as opt
from . import config as cfg
from . import estimate as E
from .coefficients import CATALOGUE
from .rerun import build_candidates_with_capacity, load_inputs, summarise

BUDGET = cfg.SENSITIVITY_BUDGET_USD

# Cost ranges. The two Phase 5 flagged as weakest, plus the others' published spans.
COST_SCENARIOS = {
    "cool_roof": (5_400.0, 48_400.0),        # $0.50-$4.50/sq ft
    "pocket_park": (10_800.0, 500_000.0),    # sourced LandCare low end -> 2x assumed
    "street_trees": (1_400.0, 4_300.0),      # 2015 cost -> average contract bid
    "green_roof": (107_600.0, 376_700.0),    # $10-$35/sq ft
    "cool_pavement": (6_500.0, 15_100.0),    # $0.60-$1.40/sq ft
}


def solve(cooling_fn, cost_overrides: dict | None = None) -> dict:
    """Rebuild candidates and solve at BUDGET under one scenario."""
    hotspots, matrix = load_inputs()

    original = {}
    if cost_overrides:
        for key, value in cost_overrides.items():
            item = IV.BY_ID[key]
            original[key] = item.cost_per_unit_usd
            # Intervention is frozen; rebuild the entry with the new cost.
            IV.BY_ID[key] = replace_cost(item, value)
            for i, entry in enumerate(IV.CATALOGUE):
                if entry.id == key:
                    IV.CATALOGUE[i] = IV.BY_ID[key]
    try:
        E.reset_cap_counter()
        candidates, merged = build_candidates_with_capacity(hotspots, matrix, cooling_fn)
        lookup = {r["cell_id"]: r for r in merged.to_dict("records")}
        chosen = opt.solve_knapsack(candidates, BUDGET)
        scores = summarise(chosen, BUDGET, lookup)
        mix = pd.Series([c.intervention_id for c in chosen]).value_counts().to_dict()
        spend = {}
        for c in chosen:
            spend[c.intervention_id] = spend.get(c.intervention_id, 0.0) + c.cost
        scores["mix"] = {k: int(v) for k, v in mix.items()}
        scores["spend"] = {k: round(v) for k, v in spend.items()}
        scores["cap_rate_pct"] = E.cap_rate()
        scores["dominant_intervention"] = max(spend, key=spend.get) if spend else None
        scores["dominant_share"] = (max(spend.values()) / sum(spend.values())
                                    if spend else 0.0)
        return scores
    finally:
        for key, value in original.items():
            IV.BY_ID[key] = replace_cost(IV.BY_ID[key], value)
            for i, entry in enumerate(IV.CATALOGUE):
                if entry.id == key:
                    IV.CATALOGUE[i] = IV.BY_ID[key]


def replace_cost(item: IV.Intervention, cost: float) -> IV.Intervention:
    """Frozen dataclass, so rebuild it with a different cost."""
    return IV.Intervention(
        id=item.id, name=item.name, description=item.description,
        modifies=item.modifies, unit=item.unit, unit_area_m2=item.unit_area_m2,
        cost_per_unit_usd=cost, cost_source=item.cost_source,
        cost_is_assumed=item.cost_is_assumed, preconditions=item.preconditions,
        capacity=item.capacity,
    )


def main() -> int:
    print(f"Sensitivity analysis at ${BUDGET:,.0f}\n")
    scenarios: dict[str, dict] = {}

    # --- (a) coefficient sensitivity ---------------------------------------
    print("=== coefficient scenarios ===")
    for mode in ("low", "central", "high"):
        scores = solve(E.make_cooling_estimate(mode))
        scenarios[f"coefficients_{mode}"] = scores
        print(f"  all-{mode:<8s} cooling {scores['total_cooling_degc_central']:7.2f} degC  "
              f"cells {scores['cells_treated']:4d}  "
              f"dominant {scores['dominant_intervention']} "
              f"({scores['dominant_share'] * 100:.0f}% of spend)  "
              f"mix {scores['mix']}")

    central = scenarios["coefficients_central"]

    # --- (b) cost sensitivity ----------------------------------------------
    print("\n=== cost scenarios (one intervention moved at a time) ===")
    for intervention, (low, high) in COST_SCENARIOS.items():
        for label, value in (("low", low), ("high", high)):
            key = f"cost_{intervention}_{label}"
            scores = solve(E.cooling_estimate, {intervention: value})
            scenarios[key] = scores
            print(f"  {intervention:<14s} {label:<4s} ${value:>9,.0f}  "
                  f"cooling {scores['total_cooling_degc_central']:7.2f} degC  "
                  f"dominant {scores['dominant_intervention']}")

    # --- ranking stability --------------------------------------------------
    print("\n=== is the plan composition stable? ===")
    dominants = {k: v["dominant_intervention"] for k, v in scenarios.items()}
    unique = sorted(set(d for d in dominants.values() if d))
    print(f"  dominant intervention across {len(scenarios)} scenarios: {unique}")
    flips = {k: v for k, v in dominants.items()
             if v != central["dominant_intervention"]}
    if flips:
        print(f"  {len(flips)} scenario(s) change the dominant intervention:")
        for k, v in flips.items():
            print(f"    {k:<34s} -> {v}")
    else:
        print("  dominant intervention is STABLE across every scenario tested")

    # --- tornado ------------------------------------------------------------
    base = central["total_cooling_degc_central"]
    swings = []
    for name, scores in scenarios.items():
        if name == "coefficients_central":
            continue
        swings.append({
            "scenario": name,
            "cooling_degc": scores["total_cooling_degc_central"],
            "delta": scores["total_cooling_degc_central"] - base,
            "pct": (scores["total_cooling_degc_central"] - base) / base * 100 if base else 0,
            "dominant": scores["dominant_intervention"],
        })
    swings.sort(key=lambda s: abs(s["delta"]), reverse=True)

    print(f"\n=== most influential assumptions (base {base:.2f} degC) ===")
    for s in swings[:8]:
        print(f"  {s['scenario']:<34s} {s['cooling_degc']:7.2f} degC "
              f"({s['pct']:+7.1f}%)  dominant {s['dominant']}")

    top = swings[0]
    print(f"\n  MOST INFLUENTIAL: {top['scenario']} moves the estimate by "
          f"{top['pct']:+.0f}%.")

    payload = {
        "budget_usd": BUDGET,
        "base_cooling_degc": base,
        "scenarios": {k: {kk: vv for kk, vv in v.items() if kk != "by_intervention"}
                      for k, v in scenarios.items()},
        "swings": swings,
        "most_influential": top["scenario"],
        "dominant_stable": not flips,
        "dominant_values": unique,
        "note": ("All cooling figures are literature-derived estimates, not measured "
                 "outcomes. This analysis asks which assumption most changes the "
                 "answer, not what the answer is."),
    }
    cfg.SENSITIVITY_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWrote {cfg.SENSITIVITY_JSON.relative_to(cfg.REPO_ROOT).as_posix()}")
    plot_tornado(swings, base)
    return 0


def plot_tornado(swings: list[dict], base: float) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    top = swings[:10][::-1]
    labels = [s["scenario"].replace("_", " ") for s in top]
    deltas = [s["pct"] for s in top]
    colours = ["#2166ac" if d < 0 else "#d1372a" for d in deltas]

    fig, ax = plt.subplots(figsize=(10, 6), dpi=140)
    ax.barh(labels, deltas, color=colours, height=0.68)
    ax.axvline(0, color="#4a5058", linewidth=1)
    ax.set_xlabel(f"Change in total estimated cooling vs the central case "
                  f"({base:.1f} degC)  [%]", fontsize=10)
    ax.set_title("Which assumption most changes the answer?\n"
                 "$10M budget, optimised allocation, one assumption varied at a time",
                 fontsize=12, loc="left", pad=12)
    ax.grid(axis="x", color="#e9ebee", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors="#4a5058", labelsize=9, length=0)

    for i, d in enumerate(deltas):
        ax.text(d + (2 if d >= 0 else -2), i, f"{d:+.0f}%",
                va="center", ha="left" if d >= 0 else "right",
                fontsize=8.5, color="#4a5058")

    fig.text(0.01, -0.03,
             "Literature-derived estimates, not measured outcomes. The top bar is the "
             "assumption most worth validating locally.",
             fontsize=8.5, color="#8c2f1c")
    fig.tight_layout()
    fig.savefig(cfg.SENSITIVITY_PNG, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Wrote {cfg.SENSITIVITY_PNG.relative_to(cfg.REPO_ROOT).as_posix()}")


if __name__ == "__main__":
    raise SystemExit(main())
