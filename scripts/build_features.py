"""Phase 2 orchestrator — build the modelling-ready feature matrix.

Runs every feature module against the 11,229 UHI training points, merges the
results onto the original rows, writes ``data/processed/features.csv``, and
regenerates ``docs/PHASE2_REPORT.md`` and ``docs/feature_correlation.png``.

No model is trained here. Phase 2 produces features and describes them; Phase 3
is where anything gets fitted.

Usage
-----
    python scripts/build_features.py                 # all modules
    python scripts/build_features.py --only buildings osm_proximity
    python scripts/build_features.py --clear-cache   # force a cold rebuild
"""

from __future__ import annotations

import argparse
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from features import albedo, buildings, config as cfg, landsat_lst, osm_proximity  # noqa: E402
from features import extra_features, sentinel2_indices  # noqa: E402
from features.common import CACHE, ModuleResult  # noqa: E402

MODULES = [
    ("sentinel2_indices", sentinel2_indices),
    ("landsat_lst", landsat_lst),
    ("albedo", albedo),
    ("buildings", buildings),
    ("osm_proximity", osm_proximity),
    ("extra_features", extra_features),
]

ORIGINAL_COLUMNS = ["datetime", "Longitude", "Latitude", "UHI Index"]
TARGET = "UHI Index"

# Sanity check (brief section 5): the sign each feature should take against the
# UHI Index if the extraction is sound. Only features with a firm physical
# expectation are listed.
EXPECTED_SIGNS = {
    "ndvi_point": -1, "ndvi_mean_100m": -1,
    "ndbi_point": +1, "ndbi_mean_100m": +1,
    "albedo_point": -1, "albedo_mean_100m": -1,
    "building_area_frac_200m": +1,
    "dist_to_water_m": +1,
    # Closer to a major road should mean more traffic waste heat and more
    # asphalt thermal mass, so distance should rise as the index falls.
    "dist_to_major_road_m": -1,
}

# A tripwire is only useful if it keeps firing. Where a violation has been
# investigated and traced to something other than an extraction bug, the finding
# is recorded here and printed alongside the violation — the check still reports
# it, the reader still learns it is not an unexamined error.
INVESTIGATED_VIOLATIONS = {
    "albedo_mean_100m": (
        "Investigated, not an extraction bug. Values are physically sound "
        "(p5-p95 = 0.099-0.235, typical urban broadband albedo) and the formula and "
        "bands check out. The positive sign is a cast-shadow effect: apparent albedo "
        "from a single mid-morning Sentinel-2 overpass tracks building **height** "
        "(r = -0.28 with mean roof height, -0.31 with max) far more than built-up "
        "density (r = -0.06). Manhattan's tall canyons are full of shadow, so they read "
        "dark and are genuinely cooler at street level; the low-rise Bronx reads bright "
        "and runs hot. Holding NDVI constant, albedo-vs-LST recovers the expected "
        "negative sign in every quintile. So this column partly encodes urban form, not "
        "surface reflectivity, and should be treated as such in Phase 3. A residual "
        "(+0.14 within each borough, +0.21 partialling out height) is not fully explained."
    ),
}


# ---------------------------------------------------------------------------
# Reporting helpers
# ---------------------------------------------------------------------------
def correlation_table(frame: pd.DataFrame, feature_columns: list[str]) -> pd.DataFrame:
    rows = []
    target = frame[TARGET]
    for column in feature_columns:
        series = frame[column]
        both = series.notna() & target.notna()
        n = int(both.sum())
        if n < 3 or series[both].nunique() < 2:
            r = np.nan
        else:
            r = float(np.corrcoef(series[both], target[both])[0, 1])
        rows.append({"feature": column, "pearson_r": r, "abs_r": abs(r) if r == r else np.nan,
                     "n": n})
    return pd.DataFrame(rows).sort_values("abs_r", ascending=False, na_position="last")


def correlation_heatmap(frame: pd.DataFrame, feature_columns: list[str], out_png: Path) -> None:
    """Feature-vs-feature correlation matrix, with the target as the first row."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    columns = [TARGET] + feature_columns
    matrix = frame[columns].corr(numeric_only=True)

    size = max(7.0, 0.42 * len(columns))
    fig, ax = plt.subplots(figsize=(size, size * 0.86), dpi=140)
    image = ax.imshow(matrix.to_numpy(), cmap="RdBu_r", vmin=-1, vmax=1)

    ax.set_xticks(range(len(columns)))
    ax.set_yticks(range(len(columns)))
    ax.set_xticklabels(columns, rotation=90, fontsize=7.5, color="#333")
    ax.set_yticklabels(columns, fontsize=7.5, color="#333")
    ax.set_title("Feature correlation matrix (Pearson)\nrow 0 is the UHI Index target",
                 fontsize=11, loc="left", pad=12)

    # Highlight the target row/column — it is the one readers actually want.
    ax.add_patch(plt.Rectangle((-0.5, -0.5), len(columns), 1, fill=False,
                               edgecolor="#111", linewidth=1.4))
    ax.add_patch(plt.Rectangle((-0.5, -0.5), 1, len(columns), fill=False,
                               edgecolor="#111", linewidth=1.4))

    bar = fig.colorbar(image, ax=ax, shrink=0.7)
    bar.set_label("Pearson r", fontsize=9)
    ax.set_xticks(np.arange(len(columns) + 1) - 0.5, minor=True)
    ax.set_yticks(np.arange(len(columns) + 1) - 0.5, minor=True)
    ax.grid(which="minor", color="white", linewidth=0.6)
    ax.tick_params(which="minor", length=0)

    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def format_report(
    frame: pd.DataFrame,
    feature_columns: list[str],
    results: list[ModuleResult],
    correlations: pd.DataFrame,
    runtime_s: float,
    cache_hits: int,
    cache_misses: int,
) -> str:
    lines: list[str] = []
    add = lines.append

    add("# HeatAgent — Phase 2 Report: Feature Engineering")
    add("")
    add(f"**Generated:** {time.strftime('%d %B %Y, %H:%M')} · "
        f"**Runtime:** {runtime_s:.1f}s · "
        f"**Cache:** {cache_hits} hits / {cache_misses} misses "
        f"({cache_hits / max(cache_hits + cache_misses, 1) * 100:.0f}% hit rate)")
    add("")
    add(f"Feature matrix: **{len(frame):,} rows x {len(frame.columns)} columns** "
        f"({len(feature_columns)} engineered features + {len(ORIGINAL_COLUMNS)} original)  ")
    add(f"Output: `{cfg.FEATURES_CSV.relative_to(cfg.REPO_ROOT).as_posix()}`")
    add("")

    # ---- scope note --------------------------------------------------------
    add("> **Scope.** This phase produces features only. No model has been trained, "
        "tuned, or evaluated — that is Phase 3. Nothing here is a prediction.")
    add("")

    # ---- data sources ------------------------------------------------------
    add("## 1. Data sources")
    add("")
    add("| Source | Collection / dataset | Access | Used for |")
    add("|---|---|---|---|")
    add("| Microsoft Planetary Computer | `sentinel-2-l2a` | STAC, no account needed | NDVI, NDBI, NDWI, albedo |")
    add("| Microsoft Planetary Computer | `landsat-c2-l2` | STAC, no account needed | Land surface temperature |")
    add(f"| NYC Open Data | Building Footprints (`{cfg.NYC_BUILDINGS_RESOURCE}`) | SODA API | Building density and height |")
    add("| OpenStreetMap | Overpass API | public endpoint | Distance to water and parks |")
    add("")

    provenance: dict = {}
    for result in results:
        provenance.update(result.provenance)

    add("**Scenes actually used**")
    add("")
    if "sentinel2_scene" in provenance:
        add(f"- Sentinel-2: `{provenance['sentinel2_scene']}` — "
            f"{str(provenance.get('sentinel2_datetime'))[:10]}, "
            f"scene cloud {float(provenance.get('sentinel2_scene_cloud_pct') or 0):.2f}%, "
            f"cloud over the AOI {float(provenance.get('sentinel2_aoi_cloud_pct') or 0):.2f}%")
    if "landsat_scene" in provenance:
        add(f"- Landsat: `{provenance['landsat_scene']}` "
            f"({provenance.get('landsat_platform')}) — "
            f"{str(provenance.get('landsat_datetime'))[:10]}, "
            f"scene cloud {float(provenance.get('landsat_scene_cloud_pct') or 0):.2f}%, "
            f"cloud over the AOI {float(provenance.get('landsat_aoi_cloud_pct') or 0):.2f}%, "
            f"AOI coverage {float(provenance.get('landsat_aoi_coverage_pct') or 0):.1f}%, "
            f"**{provenance.get('landsat_offset_days'):+d} days** from the traverse "
            f"(selection stage: `{provenance.get('landsat_selection_stage')}`)")
    if "buildings_total" in provenance:
        add(f"- Buildings: {provenance['buildings_total']:,} footprints, "
            f"{provenance['buildings_with_height']:,} carrying a roof height")
    for layer in ("water", "parks"):
        key = f"osm_{layer}_polygons"
        if key in provenance:
            add(f"- OSM {layer}: {provenance[key]:,} polygons "
                f"({', '.join(provenance.get(f'osm_{layer}_tags', []))})")
    add("")

    # ---- parameters --------------------------------------------------------
    add("## 2. Extraction parameters")
    add("")
    add("| Parameter | Value |")
    add("|---|---|")
    add(f"| Raster buffer radius | {cfg.BUFFER_RADIUS_M} m |")
    add(f"| Building buffer radius | {cfg.BUILDING_BUFFER_M} m |")
    add(f"| Sentinel-2 window | `{cfg.S2_DATE_WINDOW}` |")
    add(f"| Sentinel-2 scene cloud filter | < {cfg.S2_SCENE_CLOUD_MAX}% |")
    add(f"| Landsat preferred window | `{cfg.LANDSAT_DATE_WINDOW}` |")
    add(f"| Landsat fallback window | `{cfg.LANDSAT_FALLBACK_WINDOW}` |")
    add(f"| Max cloud measured over the AOI | {cfg.AOI_CLOUD_MAX}% |")
    add(f"| Distance CRS | {cfg.METRIC_CRS} (UTM 18N) |")
    add(f"| Traverse reference date | {cfg.TRAVERSE_DATE} |")
    add("")
    add("Scene-level cloud cover describes a scene ~100-180 km across and says very "
        "little about a 10 km study area, so both satellite modules rank candidate "
        "scenes on cloud measured **inside the AOI** — from the Sentinel-2 scene "
        "classification band and the Landsat `QA_PIXEL` band respectively.")
    add("")

    # ---- feature list ------------------------------------------------------
    add("## 3. Features")
    add("")
    add("| Feature | dtype | non-null | min | max | mean | std |")
    add("|---|---|---|---|---|---|---|")
    for column in feature_columns:
        series = frame[column]
        non_null = int(series.notna().sum())
        if non_null:
            add(f"| `{column}` | {series.dtype} | {non_null:,} | "
                f"{series.min():.4g} | {series.max():.4g} | "
                f"{series.mean():.4g} | {series.std():.4g} |")
        else:
            add(f"| `{column}` | {series.dtype} | 0 | — | — | — | — |")
    add("")

    # ---- missing data ------------------------------------------------------
    add("## 4. Missing data and failures")
    add("")
    any_nan = int(frame[feature_columns].isna().any(axis=1).sum())
    pct = any_nan / len(frame) * 100
    add(f"- Rows with at least one NaN feature: **{any_nan:,} / {len(frame):,} ({pct:.2f}%)**")
    if pct > 5:
        add(f"  - Above the 5% threshold the brief flags for investigation. "
            f"Per-column counts are in the table above; the dominant cause is noted below.")
    worst = frame[feature_columns].isna().sum().sort_values(ascending=False)
    worst = worst[worst > 0]
    if len(worst):
        add("- Columns with any NaN:")
        for column, count in worst.items():
            add(f"  - `{column}`: {count:,} ({count / len(frame) * 100:.2f}%)")
    else:
        add("- No NaN values in any engineered feature.")
    add("")

    failures = [(r.name, f) for r in results for f in r.failures]
    if failures:
        add("**Failures and fallbacks logged during the run**")
        add("")
        for name, message in failures:
            add(f"- `{name}`: {message}")
    else:
        add("No tile, download, or extraction failures were recorded.")
    add("")

    # ---- correlations ------------------------------------------------------
    add("## 5. Correlation with UHI Index")
    add("")
    add("Top 10 features by absolute Pearson correlation:")
    add("")
    add("| # | Feature | Pearson r | n | Expected sign | Verdict |")
    add("|---|---|---|---|---|---|")
    top = correlations.head(10).reset_index(drop=True)
    for i, row in top.iterrows():
        expected = EXPECTED_SIGNS.get(row["feature"])
        if expected is None:
            expected_text, verdict = "—", "—"
        else:
            expected_text = "negative" if expected < 0 else "positive"
            if row["pearson_r"] != row["pearson_r"]:
                verdict = "no data"
            elif np.sign(row["pearson_r"]) == expected:
                verdict = "as expected"
            else:
                verdict = "**SIGN VIOLATION**"
        r_text = "—" if row["pearson_r"] != row["pearson_r"] else f"{row['pearson_r']:+.4f}"
        add(f"| {i + 1} | `{row['feature']}` | {r_text} | {int(row['n']):,} | "
            f"{expected_text} | {verdict} |")
    add("")

    violations = []
    for _, row in correlations.iterrows():
        expected = EXPECTED_SIGNS.get(row["feature"])
        if expected is None or row["pearson_r"] != row["pearson_r"]:
            continue
        if np.sign(row["pearson_r"]) != expected and abs(row["pearson_r"]) > 0.05:
            violations.append((row["feature"], row["pearson_r"], expected))
    if violations:
        add("**Sign checks that did not hold**")
        add("")
        for feature, r, expected in violations:
            add(f"- `{feature}`: r = {r:+.4f}, expected "
                f"{'negative' if expected < 0 else 'positive'}.")
            note = INVESTIGATED_VIOLATIONS.get(feature)
            if note:
                add(f"  {note}")
            else:
                add("  Not yet investigated — treat as a candidate extraction bug.")
    else:
        add("Every feature with a firm physical expectation carries the expected sign.")
    add("")
    add("Full matrix: `docs/feature_correlation.png`")
    add("")

    # ---- limitations -------------------------------------------------------
    add("## 6. Known limitations")
    add("")
    offset = provenance.get("landsat_offset_days")
    if offset is not None:
        add(f"1. **Landsat LST is {abs(offset)} days off the ground traverse "
            f"({'after' if offset > 0 else 'before'} it).** Every Landsat 8/9 overpass "
            f"of NYC inside the brief's 2021-07-15..31 window is 76-100% clouded over "
            f"the AOI; the only sub-20% scenes in that window are Landsat 7, which "
            f"carries no ST_B10 thermal band and has SLC-off scan gaps. The selector "
            f"therefore widened its window and took the clearest usable scene. LST here "
            f"describes the *spatial pattern* of surface heat, not conditions on the "
            f"afternoon the readings were taken.")
    else:
        add("1. **No usable Landsat scene was found**, so LST columns are entirely NaN.")
    add("2. **Single-scene selection.** Each satellite feature comes from one overpass "
        "rather than a multi-date composite, so transient conditions on that day — haze, "
        "a wet surface, low sun angle — propagate into every feature derived from it.")
    add("3. **Sentinel-2 and Landsat are different days**, so NDVI/NDBI/albedo and LST are "
        "not simultaneous with each other either.")
    add("4. **Building heights are not universal.** Footprints without a recorded roof "
        "height are excluded from the height statistics rather than imputed; "
        "`building_height_n_200m` records how many contributed to each point.")
    add("5. **Buffer statistics ignore the road surface the reading was taken from.** "
        f"A {cfg.BUFFER_RADIUS_M} m buffer mixes street, kerb, and building interiors, so "
        "the buffer mean is a context measure, not a surface measure.")
    add("")

    # ---- reproducing -------------------------------------------------------
    add("## 7. Reproducing")
    add("")
    add("```bash")
    add("python scripts/build_features.py                # uses the on-disk cache")
    add("python scripts/build_features.py --clear-cache  # cold rebuild from source")
    add("```")
    add("")
    add("Every parameter above lives in `scripts/features/config.py`; the run is fully "
        "described by that file plus `data/raw/uhi_training.csv`. Scene choices are "
        "cached as decision records in `data/processed/cache/`, so a rebuild reuses the "
        "same scenes rather than silently drifting to a new one.")
    add("")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="*", metavar="MODULE",
                        help="run only these modules (default: all)")
    parser.add_argument("--clear-cache", action="store_true",
                        help="delete data/processed/cache before running")
    args = parser.parse_args()

    cfg.ensure_dirs()
    if args.clear_cache and cfg.CACHE_DIR.exists():
        shutil.rmtree(cfg.CACHE_DIR)
        cfg.CACHE_DIR.mkdir(parents=True, exist_ok=True)
        print("cache cleared\n")

    if not cfg.UHI_CSV.exists():
        raise SystemExit(f"{cfg.UHI_CSV} not found — run scripts/fetch_dataset.py first.")

    points = pd.read_csv(cfg.UHI_CSV)
    print(f"Loaded {len(points):,} points from "
          f"{cfg.UHI_CSV.relative_to(cfg.REPO_ROOT).as_posix()}\n")

    selected = MODULES if not args.only else [m for m in MODULES if m[0] in set(args.only)]
    if args.only and len(selected) != len(args.only):
        unknown = set(args.only) - {m[0] for m in MODULES}
        raise SystemExit(f"unknown module(s): {', '.join(sorted(unknown))}")

    CACHE.reset()
    started = time.time()
    frame = points.copy()
    results: list[ModuleResult] = []
    feature_columns: list[str] = []

    carried: list[str] = []

    for name, module in selected:
        print(f"[{name}]")
        module_started = time.time()
        try:
            features, result = module.extract(points)
        except Exception as exc:  # a module blowing up must not lose the others
            result = ModuleResult(name=name)
            result.fail(f"module raised: {type(exc).__name__}: {exc}")
            features = pd.DataFrame(index=points.index)
            print(f"  FAILED: {type(exc).__name__}: {exc}")

        for column in features.columns:
            frame[column] = features[column].to_numpy()
            feature_columns.append(column)
        results.append(result)
        print(f"  done in {time.time() - module_started:.1f}s\n")

    # With --only, carry forward the columns the skipped modules produced last
    # time. Without this a partial run silently rewrites features.csv with just
    # the selected modules' output, dropping every other feature.
    if args.only and cfg.FEATURES_CSV.exists():
        previous = pd.read_csv(cfg.FEATURES_CSV)
        if len(previous) != len(frame):
            print(f"WARNING: previous features.csv has {len(previous):,} rows but this "
                  f"run has {len(frame):,} — not carrying columns forward.\n")
        else:
            for column in previous.columns:
                if column in ORIGINAL_COLUMNS or column in feature_columns:
                    continue
                frame[column] = previous[column].to_numpy()
                carried.append(column)
            if carried:
                print(f"Carried forward {len(carried)} column(s) from the previous "
                      f"features.csv (their modules were not selected this run)")

    # --- merge on the original rows, original columns first ------------------
    feature_columns = carried + feature_columns
    ordered = [c for c in ORIGINAL_COLUMNS if c in frame.columns] + feature_columns
    frame = frame[ordered]

    cfg.FEATURES_CSV.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(cfg.FEATURES_CSV, index=False)
    runtime = time.time() - started

    print(f"Wrote {cfg.FEATURES_CSV.relative_to(cfg.REPO_ROOT).as_posix()} "
          f"({len(frame):,} rows x {len(frame.columns)} columns)")

    # --- correlations and sanity check --------------------------------------
    correlations = correlation_table(frame, feature_columns)
    print("\nTop 10 features by |Pearson r| with UHI Index")
    print("-" * 66)
    for i, row in correlations.head(10).reset_index(drop=True).iterrows():
        expected = EXPECTED_SIGNS.get(row["feature"])
        if expected is None or row["pearson_r"] != row["pearson_r"]:
            flag = ""
        elif np.sign(row["pearson_r"]) == expected:
            flag = "  (sign as expected)"
        elif row["feature"] in INVESTIGATED_VIOLATIONS:
            flag = "  <-- sign violation (investigated; see report)"
        else:
            flag = "  <-- SIGN VIOLATION, check the extraction"
        r_text = "   nan" if row["pearson_r"] != row["pearson_r"] else f"{row['pearson_r']:+.4f}"
        print(f"{i + 1:2d}. {row['feature']:<32s} r = {r_text}{flag}")

    nan_rows = int(frame[feature_columns].isna().any(axis=1).sum())
    print(f"\nRows with any NaN feature: {nan_rows:,} "
          f"({nan_rows / len(frame) * 100:.2f}%)")
    print(f"Cache: {CACHE.hits} hits / {CACHE.misses} misses ({CACHE.rate:.0f}% hit rate)")
    print(f"Runtime: {runtime:.1f}s")

    try:
        correlation_heatmap(frame, feature_columns, cfg.DOCS_DIR / "feature_correlation.png")
        print(f"Wrote docs/feature_correlation.png")
    except Exception as exc:
        print(f"correlation heatmap failed: {type(exc).__name__}: {exc}")

    report = format_report(frame, feature_columns, results, correlations,
                           runtime, CACHE.hits, CACHE.misses)
    (cfg.DOCS_DIR / "PHASE2_REPORT.md").write_text(report, encoding="utf-8")
    print("Wrote docs/PHASE2_REPORT.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
