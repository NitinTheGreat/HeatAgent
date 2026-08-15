"""Re-run the Phase 5 optimiser with real coefficients, and compare.

The optimiser itself is not modified — this injects `estimate.cooling_estimate`
where `optimize.default_cooling_estimate` was, which is exactly the seam Phase 5
was designed around. Everything else (candidate generation, the three
strategies, the evaluation) is the Phase 5 code, unchanged.

Produces the budget sweep in both units, an explicit before/after against the
provisional run, and the per-(cell, intervention) impact table.

Usage
-----
    python -m scripts.impact.rerun
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from ..recommend import config as rcfg
from ..recommend import optimize as opt
from ..recommend.interventions import BY_ID
from . import config as cfg
from . import estimate as E


def load_inputs() -> tuple[pd.DataFrame, pd.DataFrame]:
    hotspots = pd.read_csv(rcfg.HOTSPOTS_CSV)
    matrix = pd.read_csv(rcfg.PROCESSED / "applicability_matrix.csv")
    return hotspots, matrix


def build_candidates_with_capacity(hotspots, matrix, cooling_fn):
    """Phase 5's candidate builder, with each cell's capacity attached.

    The estimator needs `_capacity` to know where a deployment sits on the
    saturation curve; Phase 5's Candidate carries units but not capacity, so it
    is injected into the cell dict here.
    """
    merged = hotspots.merge(matrix, on="cell_id", how="inner")
    candidates: list[opt.Candidate] = []

    for record in merged.to_dict("records"):
        for item in opt.CATALOGUE:
            if not record.get(f"{item.id}__viable", False):
                continue
            capacity = float(record.get(f"{item.id}__capacity", 0.0))
            if capacity <= 0:
                continue
            cell = dict(record)
            cell["_capacity"] = capacity
            parcel = capacity / rcfg.CAPACITY_STEPS
            for step in range(1, rcfg.CAPACITY_STEPS + 1):
                units = parcel * step
                cost = units * item.cost_per_unit_usd
                if cost <= 0:
                    continue
                candidates.append(opt.Candidate(
                    record["cell_id"], item.id, units, cost,
                    cooling_fn(item.id, units, cell)))
    return candidates, merged


def summarise(chosen, budget, merged_lookup) -> dict:
    conv = E.conversion()
    base = opt.evaluate(chosen, budget)

    lows, centrals, highs = [], [], []
    for c in chosen:
        cell = merged_lookup.get(c.cell_id, {})
        cell = dict(cell)
        cell["_capacity"] = float(cell.get(f"{c.intervention_id}__capacity", 0.0))
        est = E.estimate(c.intervention_id, c.units, cell)
        lows.append(est.low_index)
        centrals.append(est.central_index)
        highs.append(est.high_index)

    total_low, total_central, total_high = sum(lows), sum(centrals), sum(highs)
    base.update({
        "total_cooling_index_low": total_low,
        "total_cooling_index_central": total_central,
        "total_cooling_index_high": total_high,
        "total_cooling_degc_low": total_low * conv.slope_lo,
        "total_cooling_degc_central": total_central * conv.slope,
        "total_cooling_degc_high": total_high * conv.slope_hi,
        "mean_cooling_degc_per_treated_cell_central":
            (total_central * conv.slope / base["cells_treated"])
            if base["cells_treated"] else 0.0,
    })
    return base


def main() -> int:
    hotspots, matrix = load_inputs()
    conv = E.conversion()

    print("Re-running the Phase 5 optimiser with literature coefficients.")
    print("The optimiser is unmodified — only the cooling function is swapped.\n")
    print(f"Conversion in use: {conv.slope:.2f} degC per index unit "
          f"(95% CI {conv.slope_lo:.2f}-{conv.slope_hi:.2f}), R2 {conv.r2:.3f}")
    print("Every degC figure inherits the surface-vs-air bias documented in "
          "conversion.py.\n")

    E.reset_cap_counter()
    candidates, merged = build_candidates_with_capacity(
        hotspots, matrix, E.cooling_estimate)
    lookup = {r["cell_id"]: r for r in merged.to_dict("records")}
    print(f"{len(candidates):,} candidate parcels built")
    print(f"actionable ceiling bound on {E.cap_rate():.1f}% of "
          f"{E.CAP_EVENTS['calls']:,} estimate calls\n")

    provisional = json.loads(rcfg.OPTIMISER_RESULTS_JSON.read_text(encoding="utf-8"))

    results: dict[str, dict] = {}
    rows: list[dict] = []

    for budget in cfg.BUDGET_SWEEP_USD:
        print(f"=== budget ${budget:,.0f} ===")
        header = (f"{'strategy':<11s} {'cells':>7s} {'picks':>7s} "
                  f"{'cooling (index)':>26s} {'cooling (degC)':>24s}")
        print(header)
        print("-" * len(header))

        outcome = {}
        for name, solver in opt.STRATEGIES.items():
            chosen = solver(candidates, budget)
            scores = summarise(chosen, budget, lookup)
            outcome[name] = scores
            print(f"{name:<11s} {scores['cells_treated']:>7,} {scores['selections']:>7,} "
                  f"{scores['total_cooling_index_low']:>8.4f}-"
                  f"{scores['total_cooling_index_central']:.4f}-"
                  f"{scores['total_cooling_index_high']:<8.4f} "
                  f"{scores['total_cooling_degc_low']:>7.2f}-"
                  f"{scores['total_cooling_degc_central']:.2f}-"
                  f"{scores['total_cooling_degc_high']:<7.2f}")

            for c in chosen:
                cell = dict(lookup.get(c.cell_id, {}))
                cell["_capacity"] = float(cell.get(f"{c.intervention_id}__capacity", 0.0))
                est = E.estimate(c.intervention_id, c.units, cell)
                item = BY_ID[c.intervention_id]
                row = {
                    "budget_usd": int(budget), "strategy": name,
                    "cell_id": c.cell_id, "intervention_id": c.intervention_id,
                    "intervention": item.name, "units": round(c.units, 3),
                    "unit": item.unit, "cost_usd": round(c.cost, 2),
                    "Latitude": cell.get("Latitude"), "Longitude": cell.get("Longitude"),
                    "predicted_uhi_index": cell.get("predicted_uhi_index"),
                }
                row.update(est.as_dict())
                rows.append(row)

        naive = outcome["naive"]["total_cooling_index_central"]
        for name in ("greedy", "optimized"):
            if naive > 0:
                print(f"  {name} delivers "
                      f"{outcome[name]['total_cooling_index_central'] / naive:.2f}x naive")

        # --- before/after against the provisional run ---
        prov = provisional["results"].get(str(int(budget)), {})
        if prov:
            print("  vs Phase 5 provisional (relative to naive):")
            for name in ("greedy", "optimized"):
                p = prov[name]["total_cooling_provisional"]
                pn = prov["naive"]["total_cooling_provisional"]
                now = outcome[name]["total_cooling_index_central"] / naive if naive else 0
                then = p / pn if pn else 0
                print(f"    {name:<10s} provisional {then:.2f}x -> real {now:.2f}x")

        results[str(int(budget))] = outcome
        print()

    frame = pd.DataFrame(rows)
    frame.to_csv(cfg.IMPACT_CSV, index=False)
    print(f"Wrote {cfg.IMPACT_CSV.relative_to(cfg.REPO_ROOT).as_posix()} "
          f"({len(frame):,} rows)")

    # --- composition change, the headline before/after ---
    print("\n=== how the $10M plan changed ===")
    budget = cfg.SENSITIVITY_BUDGET_USD
    old = pd.read_csv(rcfg.RECOMMENDATIONS_CSV)
    old_mix = (old[(old.budget_usd == budget) & (old.strategy == "optimized")]
               .groupby("intervention").agg(picks=("units", "size"),
                                            spend=("cost_usd", "sum")))
    new_mix = (frame[(frame.budget_usd == budget) & (frame.strategy == "optimized")]
               .groupby("intervention").agg(picks=("units", "size"),
                                            spend=("cost_usd", "sum")))
    comparison = old_mix.join(new_mix, how="outer", lsuffix="_provisional",
                              rsuffix="_real").fillna(0)
    print(comparison.to_string())

    payload = {
        "conversion": conv.as_dict(),
        "ceiling_cap_rate_pct": E.cap_rate(),
        "ceiling_calls": E.CAP_EVENTS["calls"],
        "actionable_share": cfg.ACTIONABLE_SHARE,
        "saturation_k": cfg.SATURATION_K,
        "uncertainty_combination": cfg.UNCERTAINTY_COMBINATION,
        "results": results,
        "composition_change_10m": json.loads(comparison.to_json(orient="index")),
        "note": (
            "Cooling values are literature-derived estimates transferred from other "
            "cities, not measurements or predicted outcomes for this study area."
        ),
    }
    cfg.IMPACT_RESULTS_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nWrote {cfg.IMPACT_RESULTS_JSON.relative_to(cfg.REPO_ROOT).as_posix()}")
    plot_curve(results)
    return 0


def plot_curve(results: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    budgets = sorted(int(b) for b in results)
    conv = E.conversion()
    fig, ax = plt.subplots(figsize=(9, 5.6), dpi=140)

    styles = {"naive": ("#8b929e", "o", "Spread evenly"),
              "greedy": ("#e8873a", "s", "Best value first"),
              "optimized": ("#2166ac", "^", "Optimised")}

    for name, (colour, marker, label) in styles.items():
        central = [results[str(b)][name]["total_cooling_degc_central"] for b in budgets]
        low = [results[str(b)][name]["total_cooling_degc_low"] for b in budgets]
        high = [results[str(b)][name]["total_cooling_degc_high"] for b in budgets]
        x = [b / 1e6 for b in budgets]
        ax.fill_between(x, low, high, color=colour, alpha=0.16, linewidth=0)
        ax.plot(x, central, marker=marker, color=colour, label=label,
                linewidth=2, markersize=6)

    ax.set_xlabel("Budget (US$ millions)", fontsize=10)
    ax.set_ylabel("Total estimated cooling (degC, summed over treated cells)", fontsize=10)
    ax.set_title("Cost-benefit with literature coefficients\n"
                 "shaded bands are the real uncertainty range, not error bars",
                 fontsize=12, loc="left", pad=10)
    ax.grid(color="#e9ebee", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(fontsize=9, frameon=False)
    ax.tick_params(colors="#4a5058", labelsize=9)

    fig.text(0.01, -0.04,
             "Estimates transferred from published studies in other cities. Not "
             "measurements, and not predicted outcomes for this area.\n"
             "Summed degC across cells is a prioritisation score, not a city-wide "
             "temperature drop.",
             fontsize=8.5, color="#8c2f1c")
    fig.tight_layout()
    fig.savefig(cfg.COST_BENEFIT_REAL_PNG, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Wrote {cfg.COST_BENEFIT_REAL_PNG.relative_to(cfg.REPO_ROOT).as_posix()}")


if __name__ == "__main__":
    raise SystemExit(main())
