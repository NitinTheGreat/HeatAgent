"""Exploratory data analysis for the HeatAgent UHI training dataset.

Reads ``data/raw/uhi_training.csv`` and emits:

  * a text report, printed to stdout and written to ``docs/eda_summary.txt``
  * a histogram of the UHI Index distribution at ``docs/uhi_index_distribution.png``
  * ``web/data.json`` — one object per point for the Leaflet/Chart.js viewer

Phase 1 only: this describes the data. No feature engineering, no modelling.

Usage
-----
    python scripts/eda.py
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless: write PNG without a display server

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = REPO_ROOT / "data" / "raw" / "uhi_training.csv"
DOCS_DIR = REPO_ROOT / "docs"
WEB_DIR = REPO_ROOT / "web"
SUMMARY_TXT = DOCS_DIR / "eda_summary.txt"
HIST_PNG = DOCS_DIR / "uhi_index_distribution.png"
DATA_JSON = WEB_DIR / "data.json"

LAT_COL, LON_COL, UHI_COL, DT_COL = "Latitude", "Longitude", "UHI Index", "datetime"

# Reference envelope for the Bronx + Manhattan study area.
NYC_BBOX = {"lat_min": 40.60, "lat_max": 41.00, "lon_min": -74.20, "lon_max": -73.70}

# Single-hue sequential fill: this is one series, so one colour carries it.
BAR_FILL = "#B0502F"
INK = "#1F2328"
MUTED = "#6B7280"
GRID = "#E5E7EB"


class Report:
    """Collects report lines so they can be printed and written in one pass."""

    def __init__(self) -> None:
        self._lines: list[str] = []

    def line(self, text: str = "") -> None:
        self._lines.append(text)

    def section(self, title: str) -> None:
        self.line()
        self.line(title)
        self.line("-" * len(title))

    def render(self) -> str:
        return "\n".join(self._lines) + "\n"


def main() -> int:
    if not CSV_PATH.exists():
        raise SystemExit(
            f"{CSV_PATH} not found — run `python scripts/fetch_dataset.py` first."
        )

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    WEB_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(CSV_PATH)
    r = Report()

    r.line("HeatAgent — Phase 1 EDA")
    r.line("=" * 23)
    r.line(f"Source file: {CSV_PATH.relative_to(REPO_ROOT).as_posix()}")

    # --- Shape, columns, dtypes -------------------------------------------
    r.section("1. Shape, columns, dtypes")
    r.line(f"Shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
    r.line()
    r.line(f"{'column':<14}{'dtype':<14}{'non-null':>10}")
    for col in df.columns:
        r.line(f"{col:<14}{str(df[col].dtype):<14}{df[col].notna().sum():>10,}")

    # --- Missing values ----------------------------------------------------
    r.section("2. Missing values per column")
    missing = df.isna().sum()
    for col in df.columns:
        pct = missing[col] / len(df) * 100
        r.line(f"{col:<14}{missing[col]:>8,}  ({pct:.2f}%)")
    r.line()
    r.line(
        "No missing values anywhere."
        if missing.sum() == 0
        else f"Total missing cells: {missing.sum():,}"
    )

    # --- UHI Index summary stats ------------------------------------------
    uhi = df[UHI_COL]
    r.section("3. UHI Index summary statistics")
    stats = {
        "count": f"{uhi.count():,}",
        "min": f"{uhi.min():.6f}",
        "max": f"{uhi.max():.6f}",
        "mean": f"{uhi.mean():.6f}",
        "median": f"{uhi.median():.6f}",
        "std": f"{uhi.std():.6f}",
        "range": f"{uhi.max() - uhi.min():.6f}",
    }
    for key, val in stats.items():
        r.line(f"{key:<10}{val:>14}")
    r.line()
    r.line("Percentiles:")
    for q in (0.01, 0.05, 0.25, 0.50, 0.75, 0.95, 0.99):
        r.line(f"  p{int(q * 100):<3}{uhi.quantile(q):>14.6f}")

    # --- Spatial extent ----------------------------------------------------
    lat, lon = df[LAT_COL], df[LON_COL]
    r.section("4. Spatial extent (bounding box)")
    r.line(f"Latitude : {lat.min():.6f} to {lat.max():.6f}  (span {lat.max() - lat.min():.6f} deg)")
    r.line(f"Longitude: {lon.min():.6f} to {lon.max():.6f}  (span {lon.max() - lon.min():.6f} deg)")
    r.line(f"Centroid : {lat.mean():.6f}, {lon.mean():.6f}")
    inside = (
        NYC_BBOX["lat_min"] <= lat.min()
        and lat.max() <= NYC_BBOX["lat_max"]
        and NYC_BBOX["lon_min"] <= lon.min()
        and lon.max() <= NYC_BBOX["lon_max"]
    )
    r.line()
    r.line(
        "CONFIRMED: bounding box falls inside the NYC Bronx/Manhattan envelope "
        f"(lat {NYC_BBOX['lat_min']}-{NYC_BBOX['lat_max']}, "
        f"lon {NYC_BBOX['lon_min']}-{NYC_BBOX['lon_max']})."
        if inside
        else "WARNING: bounding box extends outside the expected NYC envelope."
    )

    # --- Temporal extent ---------------------------------------------------
    ts = pd.to_datetime(df[DT_COL], dayfirst=True, errors="coerce")
    r.section("5. Temporal extent")
    r.line(f"Earliest: {ts.min()}")
    r.line(f"Latest  : {ts.max()}")
    r.line(f"Distinct timestamps: {ts.nunique():,}")
    r.line(f"Distinct calendar dates: {ts.dt.date.nunique()} ({', '.join(str(d) for d in sorted(ts.dt.date.unique()))})")
    r.line(f"Unparseable timestamps: {int(ts.isna().sum())}")

    # --- Data quality ------------------------------------------------------
    r.section("6. Data quality checks")
    dup_rows = int(df.duplicated().sum())
    dup_coords = int(df.duplicated(subset=[LAT_COL, LON_COL]).sum())
    r.line(f"Fully duplicated rows: {dup_rows:,}")
    r.line(f"Rows sharing a lat/lon pair with an earlier row: {dup_coords:,}")

    q1, q3 = uhi.quantile(0.25), uhi.quantile(0.75)
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    outliers = int(((uhi < lo) | (uhi > hi)).sum())
    r.line()
    r.line(f"IQR outlier fence: [{lo:.6f}, {hi:.6f}]")
    r.line(f"Points outside the fence: {outliers:,} ({outliers / len(df) * 100:.2f}%)")
    zeros_or_neg = int((uhi <= 0).sum())
    r.line(f"Non-positive UHI Index values: {zeros_or_neg:,}")
    r.line(f"Values below 1.0 (cooler than city mean): {int((uhi < 1.0).sum()):,}")
    r.line(f"Values above 1.0 (warmer than city mean): {int((uhi > 1.0).sum()):,}")

    # --- Histogram ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(8.5, 4.8), dpi=150)
    ax.hist(uhi, bins=60, color=BAR_FILL, edgecolor="white", linewidth=0.4)

    ax.set_title("Distribution of UHI Index", fontsize=13, color=INK, pad=12, loc="left")
    ax.set_xlabel("UHI Index (1.0 = city-wide mean temperature)", fontsize=10, color=MUTED)
    ax.set_ylabel("Number of measurement points", fontsize=10, color=MUTED)

    ax.axvline(uhi.mean(), color=INK, linewidth=1.2, linestyle="--")
    ax.annotate(
        f"mean {uhi.mean():.4f}",
        xy=(uhi.mean(), ax.get_ylim()[1] * 0.94),
        xytext=(6, 0),
        textcoords="offset points",
        fontsize=9,
        color=INK,
    )

    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9, length=0)

    fig.text(
        0.125,
        -0.02,
        f"n = {len(uhi):,} ground-traverse points, Bronx & Manhattan, 24 July 2021",
        fontsize=8.5,
        color=MUTED,
    )
    fig.tight_layout()
    fig.savefig(HIST_PNG, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # --- web/data.json -----------------------------------------------------
    payload = [
        {"lat": round(float(a), 6), "lon": round(float(b), 6), "uhi_index": round(float(c), 4)}
        for a, b, c in zip(lat.to_numpy(), lon.to_numpy(), uhi.to_numpy())
    ]
    DATA_JSON.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")

    r.section("7. Outputs written")
    r.line(f"{HIST_PNG.relative_to(REPO_ROOT).as_posix():<34}histogram, 60 bins")
    r.line(f"{DATA_JSON.relative_to(REPO_ROOT).as_posix():<34}{len(payload):,} points, uhi_index rounded to 4 dp")
    r.line(f"{SUMMARY_TXT.relative_to(REPO_ROOT).as_posix():<34}this report")

    text = r.render()
    print(text)
    SUMMARY_TXT.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
