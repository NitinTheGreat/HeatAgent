"""The tool layer — the only route by which any number enters the agentic system.

**No computation happens here.** Every function imports the verified Phase 3-6
modules and calls them. The tools reshape results into typed structures and
attach provenance; they never derive, adjust, or infer a value.

That restriction is what makes the agentic layer defensible. An agent can choose
*which* tool to call and *how to describe* the answer, but it has no path to a
number that some deterministic module did not produce. `guardrails.py` then
audits generated prose against the ledger these tools populate.

Every tool here is independently callable and testable with no LLM in the loop —
`python -m scripts.agents.tools` exercises all of them.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pandas as pd

from ..impact import config as icfg
from ..recommend import config as rcfg
from . import config as acfg
from .provenance import Ledger

# --------------------------------------------------------------------------
# Cached artefacts. Every one of these was produced by a verified phase; the
# tools read them rather than recomputing, so agent answers and dashboard
# figures cannot drift apart.
# --------------------------------------------------------------------------
_CACHE: dict[str, Any] = {}


def _load(name: str, loader):
    if name not in _CACHE:
        _CACHE[name] = loader()
    return _CACHE[name]


def _hotspots() -> pd.DataFrame:
    return _load("hotspots", lambda: pd.read_csv(rcfg.HOTSPOTS_CSV))


def _applicability() -> pd.DataFrame:
    return _load("applicability",
                 lambda: pd.read_csv(rcfg.PROCESSED / "applicability_matrix.csv"))


def _impact() -> pd.DataFrame:
    return _load("impact", lambda: pd.read_csv(icfg.IMPACT_CSV))


def _impact_summary() -> dict:
    return _load("impact_summary", lambda: json.loads(
        (icfg.WEB_LAYERS_DIR / "impact_summary.json").read_text(encoding="utf-8")))


def _hotspot_summary() -> dict:
    return _load("hotspot_summary", lambda: json.loads(
        rcfg.HOTSPOT_SUMMARY_JSON.read_text(encoding="utf-8")))


def _applicability_summary() -> dict:
    return _load("applicability_summary", lambda: json.loads(
        (rcfg.DOCS_DIR / "applicability_summary.json").read_text(encoding="utf-8")))


def _sensitivity() -> dict:
    return _load("sensitivity", lambda: json.loads(
        icfg.SENSITIVITY_JSON.read_text(encoding="utf-8")))


def _conversion() -> dict:
    return _load("conversion", lambda: json.loads(
        icfg.CONVERSION_JSON.read_text(encoding="utf-8")))


def _catalogue_ids() -> list[str]:
    from ..recommend.interventions import CATALOGUE
    return [item.id for item in CATALOGUE]


# --------------------------------------------------------------------------
# Toolbox
# --------------------------------------------------------------------------
@dataclass
class Toolbox:
    """Typed tools bound to one provenance ledger.

    Bind at construction so every call is recorded automatically; an agent
    cannot call a tool without leaving a trace.
    """

    ledger: Ledger = field(default_factory=Ledger)

    # -- helpers ----------------------------------------------------------
    def _record(self, tool: str, params: dict, result: Any) -> Any:
        import time
        started = time.perf_counter()
        self.ledger.record(tool, params, result,
                           (time.perf_counter() - started) * 1000)
        return result

    # -- 1. hotspots -------------------------------------------------------
    def get_hotspots(self, top_percent: float = 10.0, borough: str | None = None,
                     limit: int = 10) -> dict:
        """Ranked heat hotspots from Phase 5's percentile detection.

        Returns the top `limit` cells with predicted UHI Index (dimensionless,
        study mean ~1.0) and percentile rank, plus counts by borough.

        Ranking is by PERCENTILE, never an absolute index threshold — the model
        compresses toward the mean, so a fixed cut would select on values it
        cannot produce faithfully.

        Source: data/processed/hotspots.csv (scripts/recommend/hotspots.py).
        Caveat: hotspots are the model's opinion, not measured ground truth.
        """
        frame = _hotspots()
        summary = _hotspot_summary()

        if top_percent != summary["percentile"] and top_percent != 100 - summary["percentile"]:
            # The cached set is the 90th percentile. A different cut is a
            # subset of it only when stricter; anything looser is unavailable
            # without re-running Phase 5, and the tool says so rather than
            # inventing cells.
            wanted = 100.0 - float(top_percent)
            if wanted < summary["percentile"]:
                return self._record("get_hotspots",
                                    {"top_percent": top_percent, "borough": borough},
                                    {"error": f"only the top "
                                     f"{100 - summary['percentile']:.0f}% is precomputed; "
                                     f"a looser cut needs scripts/recommend/hotspots.py "
                                     f"re-run with HOTSPOT_PERCENTILE changed",
                                     "available_top_percent": 100 - summary["percentile"]})
            frame = frame[frame["percentile_rank"] >= wanted]

        scoped = frame
        if borough:
            north = frame["Latitude"] >= rcfg.BOROUGH_LAT_SPLIT
            scoped = frame[north] if borough.lower() == "bronx" else frame[~north]

        top = scoped.nlargest(limit, rcfg.PREDICTED_COLUMN)
        result = {
            "total_hotspots": int(len(frame)),
            "in_scope": int(len(scoped)),
            "scope": borough or "all",
            "percentile_cut": float(summary["percentile"]),
            "cells_scored": int(summary["cells_scored"]),
            "bronx_hotspots": int(summary["bronx_hotspots"]),
            "manhattan_hotspots": int(summary["manhattan_hotspots"]),
            "predicted_min": float(scoped[rcfg.PREDICTED_COLUMN].min()) if len(scoped) else None,
            "predicted_max": float(scoped[rcfg.PREDICTED_COLUMN].max()) if len(scoped) else None,
            "top_cells": [
                {"cell_id": r["cell_id"],
                 "predicted_uhi_index": round(float(r[rcfg.PREDICTED_COLUMN]), 4),
                 "percentile_rank": round(float(r["percentile_rank"]), 1),
                 "latitude": round(float(r["Latitude"]), 5),
                 "longitude": round(float(r["Longitude"]), 5)}
                for r in top.to_dict("records")
            ],
            "ranking_basis": "percentile of predicted UHI Index (not an absolute threshold)",
            "source": "scripts/recommend/hotspots.py",
        }
        return self._record("get_hotspots",
                            {"top_percent": top_percent, "borough": borough,
                             "limit": limit}, result)

    # -- 2. explain a hotspot ---------------------------------------------
    def explain_hotspot(self, cell_id: str) -> dict:
        """SHAP driver breakdown for one hotspot, split by what a city can change.

        `diagnostic` drivers explain the heat but cannot be altered (building
        height, elevation, distance to water). `actionable` drivers can
        (vegetation, built surface). `actionable_share` is the fraction of this
        cell's total attribution that is reachable at all.

        Source: data/processed/hotspots.csv, SHAP over models/xgb_baseline.joblib.
        Caveat: SHAP explains the model, not the city.
        """
        frame = _hotspots()
        match = frame[frame["cell_id"] == cell_id]
        if match.empty:
            return self._record("explain_hotspot", {"cell_id": cell_id},
                                {"error": f"no hotspot with id {cell_id}"})

        row = match.iloc[0].to_dict()

        def parse(text: str) -> list[dict]:
            out = []
            if not isinstance(text, str):
                return out
            for chunk in filter(None, (c.strip() for c in text.split(";"))):
                for i in range(len(chunk) - 1, 0, -1):
                    if chunk[i] in "+-":
                        try:
                            out.append({"feature": chunk[:i],
                                        "shap_effect": round(float(chunk[i:]), 6)})
                        except ValueError:
                            pass
                        break
            return out

        result = {
            "cell_id": cell_id,
            "predicted_uhi_index": round(float(row[rcfg.PREDICTED_COLUMN]), 4),
            "percentile_rank": round(float(row["percentile_rank"]), 1),
            "diagnostic_drivers": parse(row.get("diagnostic_drivers", "")),
            "actionable_drivers": parse(row.get("actionable_drivers", "")),
            "actionable_share": round(float(row.get("actionable_share", 0) or 0), 4),
            "diagnostic_share": round(float(row.get("diagnostic_share", 0) or 0), 4),
            "constraint": ("Only the actionable share can be influenced by any "
                           "intervention. The rest is fixed urban form."),
            "source": "scripts/recommend/hotspots.py (SHAP over the Phase 3 model)",
        }
        return self._record("explain_hotspot", {"cell_id": cell_id}, result)

    # -- 3. applicability --------------------------------------------------
    def check_applicability(self, cell_id: str | None = None) -> dict:
        """Which interventions are physically viable, and why others are not.

        With `cell_id`, returns that cell's viability and the specific exclusion
        reason with the offending value. Without it, returns study-wide counts.

        Source: scripts/recommend/applicability.py.
        Caveat: rules are heuristic screening, not site survey. "Viable" means
        plausible, not approved.
        """
        if cell_id is None:
            summary = _applicability_summary()
            result = {
                "hotspots_screened": summary["hotspots_screened"],
                "hotspots_with_no_viable_intervention":
                    summary["hotspots_with_no_viable_intervention"],
                "by_intervention": {
                    k: {"name": v["name"], "viable_cells": v["viable_cells"],
                        "viable_pct": round(v["viable_pct"], 1),
                        "median_capacity_units": v["median_capacity_units"],
                        "unit": v["unit"],
                        "top_exclusion_reasons": v["top_exclusion_reasons"]}
                    for k, v in summary["by_intervention"].items()
                },
                "source": "scripts/recommend/applicability.py",
            }
            return self._record("check_applicability", {"cell_id": None}, result)

        frame = _applicability()
        match = frame[frame["cell_id"] == cell_id]
        if match.empty:
            return self._record("check_applicability", {"cell_id": cell_id},
                                {"error": f"no hotspot with id {cell_id}"})
        row = match.iloc[0].to_dict()
        interventions = {}
        for key in row:
            if key.endswith("__viable"):
                iv = key.replace("__viable", "")
                interventions[iv] = {
                    "viable": bool(row[key]),
                    "capacity_units": float(row.get(f"{iv}__capacity", 0) or 0),
                    "reason": row.get(f"{iv}__reason", "") or "",
                }
        result = {"cell_id": cell_id, "interventions": interventions,
                  "source": "scripts/recommend/applicability.py"}
        return self._record("check_applicability", {"cell_id": cell_id}, result)

    # -- 4. allocation -----------------------------------------------------
    def allocate_budget(self, budget_usd: float, strategy: str = "optimized",
                        borough: str | None = None) -> dict:
        """The intervention plan for a budget, from Phase 5's optimiser.

        Reads the precomputed Phase 6 allocation (real coefficients). Returns
        spend and selection counts by intervention, and the cells treated.

        Strategies: "optimized" (MILP), "greedy", "naive" (spread evenly).

        Source: scripts/recommend/optimize.py via scripts/impact/rerun.py.
        Caveat: the optimiser's selection is authoritative — it is not to be
        second-guessed or adjusted.
        """
        frame = _impact()
        budgets = sorted(frame["budget_usd"].unique())
        if budget_usd not in budgets:
            nearest = min(budgets, key=lambda b: abs(b - budget_usd))
            return self._record("allocate_budget",
                                {"budget_usd": budget_usd, "strategy": strategy},
                                {"error": f"no precomputed plan at ${budget_usd:,.0f}",
                                 "available_budgets": [int(b) for b in budgets],
                                 "nearest_available": int(nearest)})

        sub = frame[(frame.budget_usd == budget_usd) & (frame.strategy == strategy)]
        if borough:
            north = sub["Latitude"] >= rcfg.BOROUGH_LAT_SPLIT
            sub = sub[north] if borough.lower() == "bronx" else sub[~north]

        by_iv = {}
        for iv, group in sub.groupby("intervention_id"):
            by_iv[iv] = {
                "name": group["intervention"].iloc[0],
                "selections": int(len(group)),
                "cells": int(group["cell_id"].nunique()),
                "total_cost_usd": round(float(group["cost_usd"].sum()), 2),
                "total_units": round(float(group["units"].sum()), 2),
                "unit": group["unit"].iloc[0],
            }

        result = {
            "budget_usd": float(budget_usd),
            "strategy": strategy,
            "scope": borough or "all",
            "selections": int(len(sub)),
            "cells_treated": int(sub["cell_id"].nunique()),
            "total_cost_usd": round(float(sub["cost_usd"].sum()), 2),
            "by_intervention": by_iv,
            # Compared against the whole catalogue, not just what appears in the
            # results file: an intervention selected at NO budget would otherwise
            # be invisible here, which is exactly the case a planner asks about.
            "interventions_not_selected": sorted(
                set(_catalogue_ids()) - set(sub["intervention_id"].unique())),
            "source": "scripts/recommend/optimize.py (MILP) via scripts/impact/rerun.py",
        }
        return self._record("allocate_budget",
                            {"budget_usd": budget_usd, "strategy": strategy,
                             "borough": borough}, result)

    # -- 5. impact ---------------------------------------------------------
    def estimate_impact(self, budget_usd: float, strategy: str = "optimized",
                        borough: str | None = None) -> dict:
        """Estimated cooling for an allocation, as a RANGE, in both units.

        Returns low/central/high in degC and in UHI Index units. Never returns a
        bare central value — the range is the result.

        Source: scripts/impact/estimate.py with literature coefficients.
        Caveats: literature-transferred estimates, no field validation. Summed
        degC across cells is a prioritisation score, not a city-wide temperature
        drop. The degC conversion approximates air temperature from surface
        temperature with a known upward bias.
        """
        frame = _impact()
        sub = frame[(frame.budget_usd == budget_usd) & (frame.strategy == strategy)]
        if sub.empty:
            budgets = sorted(int(b) for b in frame["budget_usd"].unique())
            return self._record("estimate_impact",
                                {"budget_usd": budget_usd, "strategy": strategy},
                                {"error": "no precomputed estimate for that combination",
                                 "available_budgets": budgets})
        if borough:
            north = sub["Latitude"] >= rcfg.BOROUGH_LAT_SPLIT
            sub = sub[north] if borough.lower() == "bronx" else sub[~north]

        conv = _conversion()
        result = {
            "budget_usd": float(budget_usd),
            "strategy": strategy,
            "scope": borough or "all",
            "cells_treated": int(sub["cell_id"].nunique()),
            "cooling_degc_low": round(float(sub["cooling_degc_low"].sum()), 2),
            "cooling_degc_central": round(float(sub["cooling_degc_central"].sum()), 2),
            "cooling_degc_high": round(float(sub["cooling_degc_high"].sum()), 2),
            "cooling_index_low": round(float(sub["cooling_index_low"].sum()), 4),
            "cooling_index_central": round(float(sub["cooling_index_central"].sum()), 4),
            "cooling_index_high": round(float(sub["cooling_index_high"].sum()), 4),
            "pct_at_actionable_ceiling": round(float(sub["ceiling_capped"].mean() * 100), 1),
            "degc_per_index_unit": round(float(conv["degc_per_index_unit"]), 2),
            "conversion_r2": round(float(conv["r2"]), 3),
            "is_estimate_not_measurement": True,
            "conversion_caveat": conv["caveat"],
            "source": "scripts/impact/estimate.py",
        }
        return self._record("estimate_impact",
                            {"budget_usd": budget_usd, "strategy": strategy,
                             "borough": borough}, result)

    # -- 6. sensitivity ----------------------------------------------------
    def run_sensitivity(self, budget_usd: float = 10_000_000) -> dict:
        """Which assumption most changes the answer.

        Returns the scenario table, the most influential assumption, and whether
        the dominant intervention is stable across scenarios.

        Source: scripts/impact/sensitivity.py.
        """
        data = _sensitivity()
        result = {
            "budget_usd": float(data["budget_usd"]),
            "base_cooling_degc": round(float(data["base_cooling_degc"]), 2),
            "most_influential_assumption": data["most_influential"],
            "dominant_intervention_stable": bool(data["dominant_stable"]),
            "dominant_values_seen": data["dominant_values"],
            "top_swings": [
                {"scenario": s["scenario"],
                 "cooling_degc": round(float(s["cooling_degc"]), 2),
                 "pct_change": round(float(s["pct"]), 1),
                 "dominant": s["dominant"]}
                for s in data["swings"][:6]
            ],
            "source": "scripts/impact/sensitivity.py",
        }
        return self._record("run_sensitivity", {"budget_usd": budget_usd}, result)

    # -- 7. coefficient provenance ----------------------------------------
    def get_coefficient_provenance(self, intervention_id: str) -> dict:
        """The citation, context and caveats behind an intervention's coefficient.

        This is what grounds any explanation of why an intervention is or is not
        recommended. Source: scripts/impact/coefficients.py.
        """
        from ..impact.coefficients import CATALOGUE, INTERVENTION_TO_COEFFICIENT
        from ..recommend.interventions import BY_ID

        key = INTERVENTION_TO_COEFFICIENT.get(intervention_id, intervention_id)
        coefficient = CATALOGUE.get(key)
        if coefficient is None:
            return self._record("get_coefficient_provenance",
                                {"intervention_id": intervention_id},
                                {"error": f"no coefficient for {intervention_id}",
                                 "available": sorted(CATALOGUE)})

        item = BY_ID.get(intervention_id)
        result = {
            "intervention_id": intervention_id,
            "label": coefficient.label,
            "low": coefficient.low,
            "central": coefficient.central,
            "high": coefficient.high,
            "units": coefficient.units,
            "spread_ratio": round(coefficient.spread_ratio, 1) if coefficient.low > 0 else None,
            "measured_quantity": coefficient.quantity,
            "time_of_day": coefficient.time_of_day,
            "climate_context": coefficient.climate,
            "sources": list(coefficient.sources),
            "caveats": list(coefficient.caveats),
            "cost_per_unit_usd": item.cost_per_unit_usd if item else None,
            "cost_source": item.cost_source if item else None,
            "cost_is_assumed": bool(item.cost_is_assumed) if item else None,
            "source": "scripts/impact/coefficients.py",
        }
        return self._record("get_coefficient_provenance",
                            {"intervention_id": intervention_id}, result)

    # -- 8. area summary ---------------------------------------------------
    def get_area_summary(self, borough: str = "all") -> dict:
        """Aggregate hotspot statistics for the Bronx, Manhattan, or both.

        Source: scripts/recommend/hotspots.py summary.
        Caveat: the borough split is a latitude line at 40.80 N, not a boundary
        polygon.
        """
        summary = _hotspot_summary()
        frame = _hotspots()
        north = frame["Latitude"] >= rcfg.BOROUGH_LAT_SPLIT

        def block(name: str, sub: pd.DataFrame, cells: int) -> dict:
            return {
                "borough": name,
                "hotspots": int(len(sub)),
                "cells_in_area": int(cells),
                "hotspot_rate_pct": round(len(sub) / cells * 100, 1) if cells else 0.0,
                "predicted_mean": round(float(sub[rcfg.PREDICTED_COLUMN].mean()), 4)
                if len(sub) else None,
                "predicted_max": round(float(sub[rcfg.PREDICTED_COLUMN].max()), 4)
                if len(sub) else None,
                "mean_actionable_share": round(float(sub["actionable_share"].mean()), 4)
                if len(sub) else None,
            }

        areas = {
            "bronx": block("Bronx", frame[north], summary["bronx_cells"]),
            "manhattan": block("Manhattan", frame[~north], summary["manhattan_cells"]),
        }
        result = {
            "scope": borough,
            "areas": areas if borough == "all" else {borough.lower(): areas[borough.lower()]},
            "borough_split_latitude": float(summary["borough_split_lat"]),
            "study_mean_actionable_share": round(float(summary["mean_actionable_share"]), 4),
            # Also emitted as a percentage. Without this an agent would have to
            # multiply by 100 itself, and that is the agent computing — the
            # guardrails correctly flagged exactly that during development.
            "study_mean_actionable_share_pct": round(
                float(summary["mean_actionable_share"]) * 100, 1),
            "study_mean_diagnostic_share_pct": round(
                float(summary["mean_diagnostic_share"]) * 100, 1),
            "source": "scripts/recommend/hotspots.py",
        }
        return self._record("get_area_summary", {"borough": borough}, result)


# --------------------------------------------------------------------------
# Self-test — every tool, no LLM
# --------------------------------------------------------------------------
def main() -> int:
    ledger = Ledger(query="tool self-test")
    box = Toolbox(ledger=ledger)

    checks = [
        ("get_hotspots", lambda: box.get_hotspots(top_percent=10, limit=3)),
        ("get_hotspots(bronx)", lambda: box.get_hotspots(borough="bronx", limit=2)),
        ("explain_hotspot", lambda: box.explain_hotspot("H0000")),
        ("check_applicability(all)", lambda: box.check_applicability()),
        ("check_applicability(cell)", lambda: box.check_applicability("H0000")),
        ("allocate_budget", lambda: box.allocate_budget(10_000_000)),
        ("allocate_budget(bad)", lambda: box.allocate_budget(7_000_000)),
        ("estimate_impact", lambda: box.estimate_impact(10_000_000)),
        ("run_sensitivity", lambda: box.run_sensitivity()),
        ("get_coefficient_provenance", lambda: box.get_coefficient_provenance("cool_roof")),
        ("get_area_summary", lambda: box.get_area_summary()),
    ]

    print(f"{'tool':<32s} {'ok':<4s} keys")
    print("-" * 92)
    failures = 0
    for name, fn in checks:
        try:
            result = fn()
            keys = ", ".join(list(result)[:5])
            flag = "ERR" if "error" in result else "ok"
            print(f"{name:<32s} {flag:<4s} {keys[:52]}")
        except Exception as exc:
            failures += 1
            print(f"{name:<32s} FAIL {type(exc).__name__}: {exc}")

    print(f"\n{len(ledger.calls)} tool calls recorded, "
          f"{sum(len(c.numeric_values()) for c in ledger.calls):,} numeric values indexed")

    # Prove the ledger can trace a real number and reject an invented one.
    impact = box.estimate_impact(10_000_000)
    real = f"{impact['cooling_degc_central']}"
    print(f"\nprovenance check")
    print(f"  real value {real:>10s} -> {len(ledger.contains_value(real))} source(s)")
    print(f"  invented   {'12345.67':>10s} -> {len(ledger.contains_value('12345.67'))} source(s)")

    ledger.save(acfg.LEDGER_DIR / "tool_selftest_ledger.json")
    print(f"\nLedger written to "
          f"{(acfg.LEDGER_DIR / 'tool_selftest_ledger.json').relative_to(acfg.REPO_ROOT).as_posix()}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
