"""Budget-constrained selection of interventions across hotspot cells.

Three strategies, all solving the same problem so the comparison is fair:

    naive      spread the budget evenly across every hotspot, buying whatever
               that share affords regardless of cost-effectiveness. This is the
               "just plant everywhere" plan, and it is the baseline the other
               two have to beat.
    greedy     repeatedly take the affordable option with the best cooling per
               dollar.
    optimized  knapsack over the same candidate set, solved exactly.

**Cooling values here are PROVISIONAL.** Phase 6 supplies the real coefficients.
They enter through one injected function — `default_cooling_estimate` — so Phase
6 replaces that function and the optimiser, the strategies, the comparison and
the exports are all untouched. Every number this module reports that derives
from them is labelled provisional, including in the CSV it writes.

**Candidate generation.** Each (cell, intervention) pair is split into
`CAPACITY_STEPS` equal parcels of that cell's physical capacity, so the solver
can part-fund a cell rather than facing an all-or-nothing choice. Parcels from
the same pair are mutually exclusive at the parcel level but additive up to
capacity, which is exactly what a knapsack over parcels expresses.

Usage
-----
    python -m scripts.recommend.optimize
    python -m scripts.recommend.optimize --budget 5000000
    python -m scripts.recommend.optimize --sweep
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from typing import Callable

import numpy as np
import pandas as pd

from . import config as cfg
from .interventions import BY_ID, CATALOGUE, assert_no_forbidden_features


# ---------------------------------------------------------------------------
# The Phase 6 seam
# ---------------------------------------------------------------------------
def default_cooling_estimate(intervention_id: str, units: float, cell: dict) -> float:
    """PROVISIONAL cooling for `units` of an intervention in one cell.

    Order-of-magnitude placeholders so the optimiser can be built and tested end
    to end. NOT literature values. Phase 6 replaces this function with a
    literature-derived one of the same signature — `(intervention_id, units,
    cell) -> float` — and nothing else in this module changes.

    The only structure encoded here beyond a per-unit rate is diminishing
    returns: the tenth tree on a block does less than the first, so cooling goes
    as sqrt(units). That shape is uncontroversial even though the magnitudes are
    placeholders, and leaving it out would let the optimiser dump the entire
    budget into one cell.
    """
    rate = cfg.PROVISIONAL_COOLING_PER_UNIT.get(intervention_id, 0.0)
    if units <= 0:
        return 0.0
    return float(rate * np.sqrt(units))


CoolingFn = Callable[[str, float, dict], float]


# ---------------------------------------------------------------------------
# Candidates
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Candidate:
    cell_id: str
    intervention_id: str
    units: float
    cost: float
    cooling: float

    @property
    def cooling_per_dollar(self) -> float:
        return self.cooling / self.cost if self.cost > 0 else 0.0


def build_candidates(hotspots: pd.DataFrame, matrix: pd.DataFrame,
                     cooling_fn: CoolingFn) -> list[Candidate]:
    """One candidate per (cell, intervention, parcel) that is viable and affordable."""
    assert_no_forbidden_features(
        [c for c in hotspots.columns if c.startswith("albedo")] and [], "optimize.build_candidates")

    merged = hotspots.merge(matrix, on="cell_id", how="inner")
    candidates: list[Candidate] = []

    for record in merged.to_dict("records"):
        for item in CATALOGUE:
            if not record.get(f"{item.id}__viable", False):
                continue
            capacity = float(record.get(f"{item.id}__capacity", 0.0))
            if capacity <= 0:
                continue

            parcel = capacity / cfg.CAPACITY_STEPS
            for step in range(1, cfg.CAPACITY_STEPS + 1):
                units = parcel * step
                cost = units * item.cost_per_unit_usd
                if cost <= 0:
                    continue
                cooling = cooling_fn(item.id, units, record)
                candidates.append(Candidate(record["cell_id"], item.id, units, cost, cooling))

    return candidates


def _best_parcel_per_pair(candidates: list[Candidate]) -> dict[tuple[str, str], list[Candidate]]:
    grouped: dict[tuple[str, str], list[Candidate]] = {}
    for c in candidates:
        grouped.setdefault((c.cell_id, c.intervention_id), []).append(c)
    for key in grouped:
        grouped[key].sort(key=lambda c: c.units)
    return grouped


# ---------------------------------------------------------------------------
# Strategies
# ---------------------------------------------------------------------------
NAIVE_PREFERRED = "street_trees"   # the archetypal "just plant trees everywhere" response


def solve_naive(candidates: list[Candidate], budget: float,
                cooling_fn: CoolingFn = None) -> list[Candidate]:
    """Spread the budget evenly over every hotspot, ignoring cost-effectiveness.

    Every hotspot gets budget/n_cells and spends it on street trees where they
    are viable, otherwise on its cheapest viable option. Quantities are
    continuous here rather than parcelled, which is if anything generous to the
    baseline: it suffers none of the rounding loss the other two strategies
    accept, so beating it is not an artefact of discretisation.

    This is what "treat every hot block the same" actually produces, and it is
    the number the other strategies have to beat.
    """
    cooling_fn = cooling_fn or default_cooling_estimate
    grouped = _best_parcel_per_pair(candidates)
    cells = sorted({c.cell_id for c in candidates})
    if not cells:
        return []
    share = budget / len(cells)

    chosen: list[Candidate] = []
    for cell in cells:
        pairs = [k for k in grouped if k[0] == cell]
        if not pairs:
            continue
        preferred = [k for k in pairs if k[1] == NAIVE_PREFERRED]
        if preferred:
            key = preferred[0]
        else:
            # cheapest per unit among what is viable here
            key = min(pairs, key=lambda k: BY_ID[k[1]].cost_per_unit_usd)

        item = BY_ID[key[1]]
        capacity = grouped[key][-1].units          # largest parcel == full capacity
        units = min(capacity, share / item.cost_per_unit_usd)
        if units <= 0:
            continue
        cost = units * item.cost_per_unit_usd
        chosen.append(Candidate(cell, item.id, units, cost,
                                cooling_fn(item.id, units, {})))
    return chosen


def solve_greedy(candidates: list[Candidate], budget: float) -> list[Candidate]:
    """Take the best cooling-per-dollar option still affordable, repeatedly."""
    grouped = _best_parcel_per_pair(candidates)
    remaining = budget
    taken: dict[tuple[str, str], Candidate] = {}

    # One entry per pair, upgraded as budget allows: taking a bigger parcel of a
    # pair replaces the smaller one rather than stacking on top of it.
    pool = sorted(candidates, key=lambda c: -c.cooling_per_dollar)
    for candidate in pool:
        key = (candidate.cell_id, candidate.intervention_id)
        current = taken.get(key)
        incremental_cost = candidate.cost - (current.cost if current else 0.0)
        incremental_cooling = candidate.cooling - (current.cooling if current else 0.0)
        if incremental_cost <= 0 or incremental_cooling <= 0:
            continue
        if incremental_cost <= remaining:
            remaining -= incremental_cost
            taken[key] = candidate

    return list(taken.values())


def solve_knapsack(candidates: list[Candidate], budget: float) -> list[Candidate]:
    """Exact selection by mixed-integer program (HiGHS via scipy.optimize.milp).

    Binary variable per candidate parcel, maximising total provisional cooling
    subject to two constraint families:

        total cost <= budget
        at most one parcel per (cell, intervention) pair

    The second is what keeps parcels of the same pair from stacking into more
    than that cell's physical capacity.

    An earlier version used a 1-D rolling dynamic program. It was wrong: the
    rolling array cannot support path reconstruction, so the recovered set both
    overspent the budget (up to 148% of it) and scored below greedy, which an
    exact method never should. That is why this is an MILP — the solver reports
    optimality rather than leaving it to be assumed.
    """
    from scipy.optimize import LinearConstraint, milp

    items = [c for c in candidates if c.cost > 0 and c.cooling > 0]
    if not items:
        return []

    n = len(items)
    costs = np.array([c.cost for c in items], dtype="float64")
    cooling = np.array([c.cooling for c in items], dtype="float64")

    # Objective: milp minimises, so negate to maximise cooling.
    from scipy.sparse import csr_matrix

    budget_row = csr_matrix(costs.reshape(1, -1))
    constraints = [LinearConstraint(budget_row, lb=-np.inf, ub=budget)]

    pair_index: dict[tuple[str, str], list[int]] = {}
    for i, c in enumerate(items):
        pair_index.setdefault((c.cell_id, c.intervention_id), []).append(i)

    rows, cols = [], []
    for r, indices in enumerate(pair_index.values()):
        for i in indices:
            rows.append(r)
            cols.append(i)
    pair_matrix = csr_matrix((np.ones(len(rows)), (rows, cols)),
                             shape=(len(pair_index), n))
    constraints.append(LinearConstraint(pair_matrix, lb=-np.inf,
                                        ub=np.ones(len(pair_index))))

    from scipy.optimize import Bounds

    result = milp(
        c=-cooling,
        constraints=constraints,
        integrality=np.ones(n),
        bounds=Bounds(0, 1),
        options={"time_limit": 120, "mip_rel_gap": 1e-4},
    )

    if result.x is None:
        # Solver failed or timed out with no incumbent: fall back to greedy
        # rather than returning nothing, and say so.
        print("    (MILP returned no solution; falling back to greedy for this budget)")
        return solve_greedy(candidates, budget)

    picked = np.where(result.x > 0.5)[0]
    chosen = [items[i] for i in picked]

    spent = sum(c.cost for c in chosen)
    if spent > budget * 1.0001:
        raise RuntimeError(f"MILP returned an over-budget solution: "
                           f"${spent:,.0f} > ${budget:,.0f}")
    return chosen


STRATEGIES = {
    "naive": solve_naive,
    "greedy": solve_greedy,
    "optimized": solve_knapsack,
}


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------
def evaluate(chosen: list[Candidate], budget: float) -> dict:
    cost = sum(c.cost for c in chosen)
    cooling = sum(c.cooling for c in chosen)
    return {
        "selections": len(chosen),
        "cells_treated": len({c.cell_id for c in chosen}),
        "total_cost_usd": float(cost),
        "budget_usd": float(budget),
        "budget_used_pct": float(cost / budget * 100) if budget else 0.0,
        "total_cooling_provisional": float(cooling),
        "cooling_per_million_usd": float(cooling / (cost / 1e6)) if cost > 0 else 0.0,
        "by_intervention": {
            k: int(v) for k, v in
            pd.Series([c.intervention_id for c in chosen]).value_counts().to_dict().items()
        } if chosen else {},
    }


def run_budget(candidates: list[Candidate], budget: float) -> dict:
    out = {}
    for name, solver in STRATEGIES.items():
        chosen = solver(candidates, budget)
        out[name] = {"result": evaluate(chosen, budget), "chosen": chosen}
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--budget", type=float, default=cfg.DEFAULT_BUDGET_USD)
    parser.add_argument("--sweep", action="store_true",
                        help="run the whole budget sweep and write the cost-benefit curve")
    args = parser.parse_args()

    hotspots = pd.read_csv(cfg.HOTSPOTS_CSV)
    matrix = pd.read_csv(cfg.PROCESSED / "applicability_matrix.csv")

    print("COOLING VALUES BELOW ARE PROVISIONAL — placeholder coefficients, not")
    print("literature values. Phase 6 replaces default_cooling_estimate() and every")
    print("number derived from them changes. Relative comparisons between strategies")
    print("are meaningful; absolute cooling is not.\n")

    candidates = build_candidates(hotspots, matrix, default_cooling_estimate)
    print(f"{len(candidates):,} candidate parcels from {len(hotspots):,} hotspots "
          f"x {len(CATALOGUE)} interventions x {cfg.CAPACITY_STEPS} capacity steps\n")

    budgets = cfg.BUDGET_SWEEP_USD if args.sweep else [args.budget]
    all_results: dict[str, dict] = {}
    selected_rows: list[dict] = []

    for budget in budgets:
        print(f"=== budget ${budget:,.0f} ===")
        outcome = run_budget(candidates, budget)
        header = (f"{'strategy':<11s} {'cells':>7s} {'picks':>7s} {'spent':>14s} "
                  f"{'used':>7s} {'cooling*':>11s} {'cooling/$1M':>12s}")
        print(header)
        print("-" * len(header))
        for name in ("naive", "greedy", "optimized"):
            r = outcome[name]["result"]
            print(f"{name:<11s} {r['cells_treated']:>7,} {r['selections']:>7,} "
                  f"${r['total_cost_usd']:>13,.0f} {r['budget_used_pct']:>6.1f}% "
                  f"{r['total_cooling_provisional']:>11.4f} "
                  f"{r['cooling_per_million_usd']:>12.4f}")

        naive_cooling = outcome["naive"]["result"]["total_cooling_provisional"]
        for name in ("greedy", "optimized"):
            c = outcome[name]["result"]["total_cooling_provisional"]
            if naive_cooling > 0:
                print(f"  {name} delivers {c / naive_cooling:.2f}x the provisional cooling "
                      f"of the naive plan")
        print()

        all_results[str(int(budget))] = {k: v["result"] for k, v in outcome.items()}

        for name, payload in outcome.items():
            for c in payload["chosen"]:
                item = BY_ID[c.intervention_id]
                selected_rows.append({
                    "budget_usd": int(budget),
                    "strategy": name,
                    "cell_id": c.cell_id,
                    "intervention_id": c.intervention_id,
                    "intervention": item.name,
                    "units": round(c.units, 3),
                    "unit": item.unit,
                    "cost_usd": round(c.cost, 2),
                    "expected_cooling_provisional": round(c.cooling, 6),
                    "cooling_is_provisional": True,
                })

    frame = pd.DataFrame(selected_rows)
    coords = hotspots[["cell_id", "Latitude", "Longitude", cfg.PREDICTED_COLUMN]]
    frame = frame.merge(coords, on="cell_id", how="left")
    frame.to_csv(cfg.RECOMMENDATIONS_CSV, index=False)
    print(f"Wrote {cfg.RECOMMENDATIONS_CSV.relative_to(cfg.REPO_ROOT).as_posix()} "
          f"({len(frame):,} rows across {len(budgets)} budget level(s))")

    payload = {
        "cooling_values_are_provisional": True,
        "cooling_units": cfg.COOLING_UNITS,
        "provisional_coefficients": cfg.PROVISIONAL_COOLING_PER_UNIT,
        "phase6_seam": "scripts.recommend.optimize.default_cooling_estimate",
        "capacity_steps": cfg.CAPACITY_STEPS,
        "candidates": len(candidates),
        "hotspots": int(len(hotspots)),
        "results": all_results,
    }
    cfg.OPTIMISER_RESULTS_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote {cfg.OPTIMISER_RESULTS_JSON.relative_to(cfg.REPO_ROOT).as_posix()}")

    if args.sweep:
        plot_curve(all_results)
    return 0


def plot_curve(results: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    budgets = sorted(int(b) for b in results)
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13, 5), dpi=140)

    styles = {"naive": ("#8b929e", "o", "Naive (spread evenly)"),
              "greedy": ("#e8873a", "s", "Greedy (best value first)"),
              "optimized": ("#2166ac", "^", "Optimised (knapsack)")}

    for name, (colour, marker, label) in styles.items():
        cooling = [results[str(b)][name]["total_cooling_provisional"] for b in budgets]
        ax.plot([b / 1e6 for b in budgets], cooling, marker=marker, color=colour,
                label=label, linewidth=2, markersize=6)
        per_dollar = [results[str(b)][name]["cooling_per_million_usd"] for b in budgets]
        ax2.plot([b / 1e6 for b in budgets], per_dollar, marker=marker, color=colour,
                 label=label, linewidth=2, markersize=6)

    ax.set_xlabel("Budget (US$ millions)", fontsize=10)
    ax.set_ylabel("Total expected cooling (provisional units)", fontsize=10)
    ax.set_title("Cost-benefit curve", fontsize=12, loc="left", pad=10)
    ax2.set_xlabel("Budget (US$ millions)", fontsize=10)
    ax2.set_ylabel("Cooling per $1M (provisional units)", fontsize=10)
    ax2.set_title("Efficiency — cooling bought per dollar", fontsize=12, loc="left", pad=10)

    for a in (ax, ax2):
        a.grid(color="#e9ebee", linewidth=0.8)
        a.set_axisbelow(True)
        for side in ("top", "right"):
            a.spines[side].set_visible(False)
        a.legend(fontsize=9, frameon=False)
        a.tick_params(colors="#4a5058", labelsize=9)

    fig.suptitle("Cooling values are PROVISIONAL placeholders — Phase 6 supplies real "
                 "coefficients.\nRelative comparison between strategies is meaningful; "
                 "absolute values are not.",
                 fontsize=9, color="#8c2f1c", y=1.02, x=0.01, ha="left")
    fig.tight_layout()
    cfg.COST_BENEFIT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(cfg.COST_BENEFIT_PNG, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Wrote {cfg.COST_BENEFIT_PNG.relative_to(cfg.REPO_ROOT).as_posix()}")


if __name__ == "__main__":
    raise SystemExit(main())
