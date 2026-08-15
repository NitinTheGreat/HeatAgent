"""Which interventions are physically viable in which hotspot cells.

For every (hotspot, intervention) pair this evaluates the catalogue's
preconditions against that cell's features and produces a boolean plus, when the
answer is no, the specific reason with the offending value in it — "no available
open land: 71% of the area is building footprint", not "not applicable".

**Constraint 2 is enforced here, twice.** Once at import, over the whole
catalogue, and again at screening time over the exact feature names this module
reads. Every read of a cell's features goes through `_read()`, which refuses
anything shadow-confounded. There is no code path that can consult an albedo
column to decide whether a roof should be painted.

Usage
-----
    python -m scripts.recommend.applicability
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from . import config as cfg
from .interventions import (
    CATALOGUE,
    assert_no_forbidden_features,
    all_referenced_features,
    is_forbidden,
)

# Guard #1: the catalogue itself, at import time.
assert_no_forbidden_features(all_referenced_features(), "applicability (catalogue import)")

COMPARATORS = {
    "<=": lambda a, b: a <= b,
    ">=": lambda a, b: a >= b,
    "<": lambda a, b: a < b,
    ">": lambda a, b: a > b,
}


def _read(cell: dict, feature: str) -> float:
    """Read one feature from a cell, refusing shadow-confounded columns.

    Guard #2: this is the only way this module reads a feature value, so an
    albedo column cannot reach a decision even if a future precondition names
    one by mistake.
    """
    if is_forbidden(feature):
        assert_no_forbidden_features([feature], "applicability._read")
    return float(cell.get(feature, np.nan))


def screen_cell(cell: dict) -> dict:
    """Viability of every catalogue intervention for one cell."""
    out: dict[str, dict] = {}
    for item in CATALOGUE:
        reasons: list[str] = []
        for feature, comparator, threshold, template in item.preconditions:
            value = _read(cell, feature)
            if np.isnan(value):
                reasons.append(f"{feature} unavailable for this cell")
                continue
            if not COMPARATORS[comparator](value, threshold):
                reasons.append(template.format(value=value))

        capacity = 0.0
        if item.capacity is not None:
            try:
                capacity = max(0.0, float(item.capacity(cell)))
            except Exception as exc:
                reasons.append(f"capacity could not be computed ({type(exc).__name__})")

        if not reasons and capacity <= 0:
            reasons.append("physically viable but zero deployable capacity in this cell")

        out[item.id] = {
            "viable": not reasons,
            "capacity_units": round(capacity, 3),
            "reason": "" if not reasons else "; ".join(reasons),
        }
    return out


def screen(hotspots: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Viability matrix over all hotspots, plus a summary of exclusion reasons."""
    rows = []
    for record in hotspots.to_dict("records"):
        screened = screen_cell(record)
        row = {"cell_id": record["cell_id"]}
        for item in CATALOGUE:
            result = screened[item.id]
            row[f"{item.id}__viable"] = result["viable"]
            row[f"{item.id}__capacity"] = result["capacity_units"]
            row[f"{item.id}__reason"] = result["reason"]
        rows.append(row)

    matrix = pd.DataFrame(rows)

    summary: dict[str, dict] = {}
    for item in CATALOGUE:
        viable = matrix[f"{item.id}__viable"]
        reasons = matrix.loc[~viable, f"{item.id}__reason"]
        # Count the leading clause of each rejection, so the dominant blocker is
        # visible rather than every unique combination of blockers.
        first = reasons.str.split(";").str[0].str.strip()
        # Strip the interpolated numbers so equivalent reasons group together.
        normalised = first.str.replace(r"[-+]?\d[\d.,]*%?", "N", regex=True)
        counts = normalised.value_counts().head(4).to_dict()
        summary[item.id] = {
            "name": item.name,
            "viable_cells": int(viable.sum()),
            "viable_pct": float(viable.mean() * 100),
            "median_capacity_units": float(matrix.loc[viable, f"{item.id}__capacity"].median())
            if viable.any() else 0.0,
            "unit": item.unit,
            "top_exclusion_reasons": {k: int(v) for k, v in counts.items()},
        }

    return matrix, summary


def main() -> int:
    if not cfg.HOTSPOTS_CSV.exists():
        raise SystemExit("hotspots.csv not found — run "
                         "`python -m scripts.recommend.hotspots` first.")

    hotspots = pd.read_csv(cfg.HOTSPOTS_CSV)
    print(f"Screening {len(hotspots):,} hotspots against {len(CATALOGUE)} interventions\n")

    matrix, summary = screen(hotspots)

    print(f"{'intervention':<34s} {'viable':>8s} {'of hotspots':>12s} "
          f"{'median capacity':>18s}")
    print("-" * 78)
    for item in CATALOGUE:
        s = summary[item.id]
        print(f"{s['name']:<34s} {s['viable_cells']:>8,} {s['viable_pct']:>11.1f}% "
              f"{s['median_capacity_units']:>10.1f} {item.unit[:7]:<7s}")

    print("\nMost common reasons an intervention was ruled out:")
    for item in CATALOGUE:
        s = summary[item.id]
        if not s["top_exclusion_reasons"]:
            print(f"  {s['name']}: viable everywhere")
            continue
        print(f"  {s['name']}:")
        for reason, count in s["top_exclusion_reasons"].items():
            print(f"    {count:>4,}  {reason}")

    none_viable = matrix[[f"{i.id}__viable" for i in CATALOGUE]].sum(axis=1) == 0
    print(f"\n  {int(none_viable.sum()):,} hotspots have no viable intervention at all "
          f"({none_viable.mean() * 100:.1f}%)")

    out_path = cfg.PROCESSED / "applicability_matrix.csv"
    matrix.to_csv(out_path, index=False)
    print(f"\nWrote {out_path.relative_to(cfg.REPO_ROOT).as_posix()}")

    summary_path = cfg.DOCS_DIR / "applicability_summary.json"
    summary_path.write_text(json.dumps({
        "hotspots_screened": int(len(hotspots)),
        "hotspots_with_no_viable_intervention": int(none_viable.sum()),
        "albedo_guard": (
            "Enforced at import over the whole catalogue and again inside "
            "applicability._read(), which is the only path by which this module "
            "reads a feature value. No albedo_* column can reach a decision."
        ),
        "by_intervention": summary,
    }, indent=2), encoding="utf-8")
    print(f"Wrote {summary_path.relative_to(cfg.REPO_ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
