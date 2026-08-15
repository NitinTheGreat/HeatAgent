"""Phase 6 exports: citation table, dashboard layers, per-cell-clipped totals.

Also fixes one thing the estimator cannot: the actionable ceiling is applied per
(cell, intervention) call, because that is the signature the optimiser uses. When
a cell receives two interventions their summed cooling can therefore slightly
exceed that cell's ceiling. It affects 3 of 459 cells at $10M and 0.22% of the
plan total — small, but reported city-wide figures are clipped to the per-cell
ceiling here rather than left marginally overstated.

Usage
-----
    python -m scripts.impact.export
"""

from __future__ import annotations

import json

import pandas as pd

from ..recommend import config as rcfg
from ..recommend.export_web import INTERVENTION_COLOURS
from . import config as cfg
from . import estimate as E
from .coefficients import CATALOGUE, UNVERIFIED_ANCHORS


def clip_to_cell_ceiling(frame: pd.DataFrame) -> pd.DataFrame:
    """Scale each cell's selections so their sum respects that cell's ceiling."""
    out = frame.copy()
    out["_cap"] = cfg.ACTIONABLE_SHARE * (out["predicted_uhi_index"] - 1.0).clip(lower=0)
    grouped = out.groupby(["budget_usd", "strategy", "cell_id"])["cooling_index_central"]
    totals = grouped.transform("sum")
    scale = (out["_cap"] / totals).clip(upper=1.0).fillna(1.0)
    for column in ("cooling_index_low", "cooling_index_central", "cooling_index_high",
                   "cooling_degc_low", "cooling_degc_central", "cooling_degc_high"):
        out[column] = out[column] * scale
    out["cell_ceiling_clipped"] = scale < 0.9999
    return out.drop(columns=["_cap"])


def write_coefficients_table() -> None:
    lines = ["# Cooling coefficient library — sources and caveats", "",
             "Literature-derived estimates transferred from published studies in other",
             "cities. **Not measurements from this study area, and not predicted outcomes.**",
             "Formatted for direct reuse in the paper.", ""]

    lines += ["| Intervention | Low | Central | High | Units | Quantity | Time of day |",
              "|---|---|---|---|---|---|---|"]
    for c in CATALOGUE.values():
        lines.append(f"| {c.label} | {c.low:g} | **{c.central:g}** | {c.high:g} | "
                     f"{c.units} | {c.quantity} | {c.time_of_day} |")
    lines.append("")

    for c in CATALOGUE.values():
        lines += [f"## {c.label}", "",
                  f"**Range:** {c.low:g} / **{c.central:g}** / {c.high:g} {c.units}"
                  + (f"  ·  high/low spread ×{c.spread_ratio:.0f}" if c.low > 0 else
                     "  ·  low bound is zero"),
                  "",
                  f"- **Measured quantity:** {c.quantity}",
                  f"- **Time of day:** {c.time_of_day}",
                  f"- **Climate context:** {c.climate}",
                  f"- **Spatial scale:** {c.scale}", "",
                  "**Sources**", ""]
        for source in c.sources:
            lines.append(f"1. {source}")
        lines += ["", "**Caveats**", ""]
        for caveat in c.caveats:
            lines.append(f"- {caveat}")
        lines.append("")

    lines += ["## Anchors that could not be verified", ""]
    for anchor in UNVERIFIED_ANCHORS:
        lines += [f"**Claim.** {anchor['claim']}", "",
                  f"**Finding.** {anchor['finding']}", "",
                  f"**Action taken.** {anchor['action']}", ""]

    cfg.COEFFICIENTS_TABLE_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {cfg.COEFFICIENTS_TABLE_MD.relative_to(cfg.REPO_ROOT).as_posix()}")


def write_geojson(frame: pd.DataFrame) -> None:
    features = []
    for row in frame.to_dict("records"):
        if pd.isna(row.get("Latitude")):
            continue
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point",
                         "coordinates": [round(row["Longitude"], 6),
                                         round(row["Latitude"], 6)]},
            "properties": {
                "b": int(row["budget_usd"]), "s": row["strategy"],
                "id": row["cell_id"], "iv": row["intervention_id"],
                "n": row["intervention"], "u": round(float(row["units"]), 2),
                "unit": row["unit"], "c": int(round(float(row["cost_usd"]))),
                # cooling in degC, as a range
                "dl": round(float(row["cooling_degc_low"]), 4),
                "dc": round(float(row["cooling_degc_central"]), 4),
                "dh": round(float(row["cooling_degc_high"]), 4),
                # and in index units
                "il": round(float(row["cooling_index_low"]), 7),
                "ic": round(float(row["cooling_index_central"]), 7),
                "ih": round(float(row["cooling_index_high"]), 7),
                "cap": bool(row.get("ceiling_capped", False)),
            },
        })
    payload = {"type": "FeatureCollection", "features": features}
    path = cfg.WEB_LAYERS_DIR / "recommendations.geojson"
    path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {path.relative_to(cfg.REPO_ROOT).as_posix()} "
          f"({len(features):,} features, {path.stat().st_size / 1e6:.1f} MB)")


def main() -> int:
    frame = pd.read_csv(cfg.IMPACT_CSV)
    clipped = clip_to_cell_ceiling(frame)
    n_clipped = int(clipped["cell_ceiling_clipped"].sum())
    print(f"{n_clipped} selection(s) scaled down so per-cell totals respect the "
          f"actionable ceiling")

    clipped.to_csv(cfg.IMPACT_CSV, index=False)
    write_coefficients_table()
    write_geojson(clipped)

    conv = E.conversion()
    impact = json.loads(cfg.IMPACT_RESULTS_JSON.read_text(encoding="utf-8"))
    sensitivity = json.loads(cfg.SENSITIVITY_JSON.read_text(encoding="utf-8"))

    totals = {}
    for budget in sorted(clipped["budget_usd"].unique()):
        totals[str(int(budget))] = {}
        for strategy in ("naive", "greedy", "optimized"):
            sub = clipped[(clipped.budget_usd == budget) & (clipped.strategy == strategy)]
            totals[str(int(budget))][strategy] = {
                "cells": int(sub["cell_id"].nunique()),
                "selections": int(len(sub)),
                "cost_usd": float(sub["cost_usd"].sum()),
                "degc_low": float(sub["cooling_degc_low"].sum()),
                "degc_central": float(sub["cooling_degc_central"].sum()),
                "degc_high": float(sub["cooling_degc_high"].sum()),
                "index_low": float(sub["cooling_index_low"].sum()),
                "index_central": float(sub["cooling_index_central"].sum()),
                "index_high": float(sub["cooling_index_high"].sum()),
                "capped_pct": float(sub["ceiling_capped"].mean() * 100) if len(sub) else 0.0,
            }

    summary = {
        "is_estimate_not_measurement": True,
        "framing": (
            "These are literature-derived estimates transferred from studies in other "
            "cities. Nothing here has been deployed or validated in this study area. "
            "The system prioritises where intervention is most cost-effective; it does "
            "not predict realised cooling outcomes."
        ),
        "conversion": conv.as_dict(),
        "actionable_share": cfg.ACTIONABLE_SHARE,
        "ceiling_bind_rate_pct": impact["ceiling_cap_rate_pct"],
        "most_influential_assumption": sensitivity["most_influential"],
        "dominant_stable": sensitivity["dominant_stable"],
        "coefficients": {
            c.id: {"low": c.low, "central": c.central, "high": c.high,
                   "units": c.units, "label": c.label,
                   "spread_ratio": round(c.spread_ratio, 1) if c.low > 0 else None}
            for c in CATALOGUE.values()
        },
        "colours": INTERVENTION_COLOURS,
        "totals": totals,
    }
    path = cfg.WEB_LAYERS_DIR / "impact_summary.json"
    path.write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(f"Wrote {path.relative_to(cfg.REPO_ROOT).as_posix()}")

    b = str(cfg.SENSITIVITY_BUDGET_USD)
    o = totals[b]["optimized"]
    print(f"\n$10M optimised, per-cell-clipped: {o['cells']} cells, "
          f"{o['degc_low']:.1f} to {o['degc_high']:.1f} degC (central "
          f"{o['degc_central']:.1f}), {o['capped_pct']:.0f}% of selections at the ceiling")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
