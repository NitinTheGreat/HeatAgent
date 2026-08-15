"""Export hotspots and recommendations for the Phase 5 dashboard.

Writes GeoJSON for the map layers plus a compact per-budget, per-strategy
recommendation payload. The budget slider on the page switches between
pre-computed sets — nothing is optimised in the browser.

Usage
-----
    python -m scripts.recommend.export_web
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from . import config as cfg
from .interventions import BY_ID, CATALOGUE, feature_role

# Colour per intervention, reused by the map legend and the popups.
INTERVENTION_COLOURS = {
    "street_trees":  "#4a9e6a",
    "cool_roof":     "#7fb0d8",
    "green_roof":    "#2e7d5b",
    "cool_pavement": "#c9a227",
    "pocket_park":   "#8e6bb5",
}

# Plain-language names for the driver breakdown in hotspot popups.
FEATURE_LABELS = {
    "building_height_mean_200m": "average building height nearby",
    "building_height_max_200m": "tallest building nearby",
    "building_height_n_200m": "buildings with known height",
    "building_count_200m": "number of buildings nearby",
    "building_area_frac_200m": "how much ground is built on",
    "elevation_m": "ground elevation",
    "dist_to_water_m": "distance to water",
    "dist_to_park_m": "distance to a park",
    "dist_to_major_road_m": "distance to a main road",
    "lst_point_c": "surface temperature here",
    "lst_mean_100m_c": "surface temperature nearby",
    "lst_std_100m_c": "how varied surface temperature is nearby",
    "ndvi_point": "greenery here",
    "ndvi_mean_100m": "greenery nearby",
    "ndvi_std_100m": "how patchy the greenery is",
    "ndbi_point": "hard built surface here",
    "ndbi_mean_100m": "hard built surface nearby",
    "ndbi_std_100m": "how varied the built surface is",
    "ndwi_point": "surface water here",
    "ndwi_mean_100m": "surface water nearby",
    "ndwi_std_100m": "how varied surface water is",
}


def _label(name: str) -> str:
    return FEATURE_LABELS.get(name, name)


def _parse_drivers(text: str) -> list[dict]:
    """'feature+0.00123; other-0.0004' -> structured, plain-language entries."""
    out = []
    if not isinstance(text, str) or not text.strip():
        return out
    for chunk in text.split(";"):
        chunk = chunk.strip()
        if not chunk:
            continue
        # The sign character separates name from value.
        for i in range(len(chunk) - 1, 0, -1):
            if chunk[i] in "+-":
                name, value = chunk[:i], chunk[i:]
                try:
                    number = float(value)
                except ValueError:
                    break
                out.append({
                    "feature": name,
                    "label": _label(name),
                    "effect": round(number, 6),
                    "direction": "hotter" if number > 0 else "cooler",
                    "role": feature_role(name),
                })
                break
    return out


def export_hotspots(hotspots: pd.DataFrame) -> int:
    features = []
    for row in hotspots.to_dict("records"):
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point",
                         "coordinates": [round(row["Longitude"], 6),
                                         round(row["Latitude"], 6)]},
            "properties": {
                "id": row["cell_id"],
                "pred": round(float(row[cfg.PREDICTED_COLUMN]), 4),
                "pct": round(float(row["percentile_rank"]), 1),
                "fixed": _parse_drivers(row.get("diagnostic_drivers", "")),
                "changeable": _parse_drivers(row.get("actionable_drivers", "")),
                "act_share": round(float(row.get("actionable_share", 0) or 0), 3),
            },
        })
    payload = {"type": "FeatureCollection", "features": features}
    path = cfg.WEB_LAYERS_DIR / "hotspots.geojson"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    return len(features)


def export_recommendations(recommendations: pd.DataFrame) -> dict:
    """One GeoJSON of every selection, plus an index by budget and strategy."""
    features = []
    for i, row in enumerate(recommendations.to_dict("records")):
        if not np.isfinite(row.get("Latitude", np.nan)):
            continue
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point",
                         "coordinates": [round(row["Longitude"], 6),
                                         round(row["Latitude"], 6)]},
            "properties": {
                "b": int(row["budget_usd"]),
                "s": row["strategy"],
                "id": row["cell_id"],
                "iv": row["intervention_id"],
                "n": row["intervention"],
                "u": round(float(row["units"]), 2),
                "unit": row["unit"],
                "c": int(round(float(row["cost_usd"]))),
                "cool": round(float(row["expected_cooling_provisional"]), 6),
            },
        })
    payload = {"type": "FeatureCollection", "features": features}
    path = cfg.WEB_LAYERS_DIR / "recommendations.geojson"
    path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    return {"features": len(features), "bytes": path.stat().st_size}


def main() -> int:
    hotspots = pd.read_csv(cfg.HOTSPOTS_CSV)
    recommendations = pd.read_csv(cfg.RECOMMENDATIONS_CSV)
    results = json.loads(cfg.OPTIMISER_RESULTS_JSON.read_text(encoding="utf-8"))
    applicability = json.loads(
        (cfg.DOCS_DIR / "applicability_summary.json").read_text(encoding="utf-8"))
    hotspot_summary = json.loads(cfg.HOTSPOT_SUMMARY_JSON.read_text(encoding="utf-8"))

    n_hotspots = export_hotspots(hotspots)
    rec_info = export_recommendations(recommendations)
    print(f"hotspots.geojson        {n_hotspots:,} features")
    print(f"recommendations.geojson {rec_info['features']:,} features "
          f"({rec_info['bytes'] / 1e6:.1f} MB)")

    summary = {
        "cooling_is_provisional": True,
        "cooling_note": (
            "Cooling values are placeholder coefficients pending Phase 6. Compare "
            "strategies against each other; do not read the absolute numbers."
        ),
        "percentile": hotspot_summary["percentile"],
        "hotspots": hotspot_summary["hotspots"],
        "cells_scored": hotspot_summary["cells_scored"],
        "bronx_hotspots": hotspot_summary["bronx_hotspots"],
        "manhattan_hotspots": hotspot_summary["manhattan_hotspots"],
        "mean_actionable_share": hotspot_summary["mean_actionable_share"],
        "mean_diagnostic_share": hotspot_summary["mean_diagnostic_share"],
        "budgets": sorted(int(b) for b in results["results"]),
        "strategies": ["naive", "greedy", "optimized"],
        "results": results["results"],
        "interventions": {
            item.id: {
                "name": item.name,
                "colour": INTERVENTION_COLOURS.get(item.id, "#8b929e"),
                "unit": item.unit,
                "cost_per_unit_usd": item.cost_per_unit_usd,
                "cost_is_assumed": item.cost_is_assumed,
                "description": item.description,
                "viable_hotspots": applicability["by_intervention"][item.id]["viable_cells"],
            }
            for item in CATALOGUE
        },
        "hotspots_with_no_option": applicability["hotspots_with_no_viable_intervention"],
    }
    path = cfg.WEB_LAYERS_DIR / "recommendation_summary.json"
    path.write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(f"recommendation_summary.json written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
