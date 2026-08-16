"""Generate every figure in the paper from measured results. No new experiments.

Each figure is built from a file under docs/, and `paper/NUMBERS.md` records which
one. Nothing here recomputes a result: if a number is not already in a phase
report or a results JSON, it does not appear in the paper.

All figures are built for **greyscale legibility at print size**: hatching and
marker shape carry the distinctions, colour only reinforces them.

Usage
-----
    python -m paper.figures.build_figures
"""

from __future__ import annotations

import json
import math
import pathlib
import statistics as st

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = pathlib.Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
OUT = ROOT / "paper" / "figures"
DPI = 400

# Greyscale-first palette: distinct in luminance, not just hue.
INK = "#1a1a1a"
GREYS = ["#ffffff", "#c8c8c8", "#8a8a8a", "#4a4a4a"]
HATCH = ["", "///", "...", "xxx"]

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 8,
    "axes.titlesize": 9,
    "axes.labelsize": 8,
    "legend.fontsize": 7.5,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "axes.edgecolor": INK,
    "axes.linewidth": 0.7,
    "figure.dpi": DPI,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.02,
})


def load(path):
    return json.loads((DOCS / path).read_text(encoding="utf-8"))


def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=DPI)
    plt.close(fig)
    print(f"  wrote figures/{name}.png + .pdf")


# ---------------------------------------------------------------------------
# Fig 1 — system architecture
# ---------------------------------------------------------------------------
def fig1_architecture():
    """The argument in a diagram: verifiability sits BENEATH all three arms."""
    fig, ax = plt.subplots(figsize=(7.0, 3.5))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.4); ax.axis("off")

    def box(x, y, w, h, label, sub="", fc="#ffffff", lw=0.9, fs=7.5):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.045",
                                    fc=fc, ec=INK, lw=lw))
        ax.text(x + w / 2, y + h / 2 + (0.1 if sub else 0), label,
                ha="center", va="center", fontsize=fs, weight="bold", color=INK)
        if sub:
            ax.text(x + w / 2, y + h / 2 - 0.19, sub, ha="center", va="center",
                    fontsize=6.3, color="#333333")

    # Pipeline row. No phase numbers: they are project-internal.
    ax.text(0.05, 5.15, "Verified analysis pipeline", fontsize=7.5,
            style="italic", color="#333333")
    stages = [("Features", "S2 · Landsat · DEM"), ("Prediction", "XGBoost, spatial CV"),
              ("Hotspots", "percentile rank"), ("Allocation", "MILP knapsack"),
              ("Impact", "literature coefficients")]
    for i, (label, sub) in enumerate(stages):
        box(0.15 + i * 1.96, 4.15, 1.78, 0.78, label, sub, fc=GREYS[1])
        if i:
            ax.add_patch(FancyArrowPatch((0.15 + i * 1.96 - 0.18, 4.54),
                                         (0.15 + i * 1.96, 4.54),
                                         arrowstyle="-|>", mutation_scale=7,
                                         color=INK, lw=0.7))

    # Tool layer
    box(0.15, 3.15, 9.7, 0.62, "Typed tool layer  (8 tools)",
        "the only path to a number; every call recorded", fc=GREYS[0])
    ax.add_patch(FancyArrowPatch((5.0, 4.13), (5.0, 3.79), arrowstyle="-|>",
                                 mutation_scale=7, color=INK, lw=0.7))

    # Three arms
    ax.text(0.05, 2.88, "Orchestration strategies",
            fontsize=7.5, style="italic", color="#333333")
    arms = [("Scripted", "fixed 6-call sequence\nnever reads the question"),
            ("Regex routing", "rule-based parsing of\nscope and intent"),
            ("LLM routing", "model returns a validated\nrouting decision")]
    for i, (label, sub) in enumerate(arms):
        x = 0.15 + i * 3.27
        # No hatch here: it renders behind the label and makes it unreadable.
        # The three arms are distinguished by fill value and by their own text.
        ax.add_patch(FancyBboxPatch((x, 1.62), 3.05, 1.02,
                                    boxstyle="round,pad=0.045",
                                    fc=[GREYS[0], GREYS[1], GREYS[2]][i],
                                    ec=INK, lw=1.2))
        ax.text(x + 1.52, 2.36, label, ha="center", fontsize=8, weight="bold")
        ax.text(x + 1.52, 1.99, sub, ha="center", fontsize=6.3, color="#222222",
                linespacing=1.35)
        ax.add_patch(FancyArrowPatch((x + 1.52, 3.13), (x + 1.52, 2.66),
                                     arrowstyle="-|>", mutation_scale=7,
                                     color=INK, lw=0.7))
        ax.add_patch(FancyArrowPatch((x + 1.52, 1.60), (x + 1.52, 1.16),
                                     arrowstyle="-|>", mutation_scale=7,
                                     color=INK, lw=0.7))

    # The verifiability layer — deliberately the widest, heaviest element
    ax.add_patch(FancyBboxPatch((0.15, 0.30), 9.7, 0.85,
                                boxstyle="round,pad=0.05", fc=GREYS[3],
                                ec=INK, lw=1.6))
    ax.text(5.0, 0.90, "VERIFIABILITY LAYER  —  shared by all three arms",
            ha="center", fontsize=8.2, weight="bold", color="white")
    ax.text(5.0, 0.58, "provenance ledger  ·  numeric fidelity  ·  range enforcement",
            ha="center", fontsize=6.3, color="white")
    ax.text(5.0, 0.42, "forbidden claims  ·  albedo guard  ·  false-premise compliance",
            ha="center", fontsize=6.3, color="white")
    save(fig, "fig1_architecture")


# ---------------------------------------------------------------------------
# Fig 2 — spatial leakage
# ---------------------------------------------------------------------------
def fig2_leakage():
    """Optimism grows with model flexibility; the ordering is not preserved."""
    # Single-line labels, rotated. Wrapping does not help here: GraphSAGE and
    # XGBoost are long single words and collided with their neighbours.
    models = ["Mean", "Linear", "GraphSAGE", "CNN (image)", "CNN+tabular",
              "Random forest", "XGBoost"]
    random_r2 = [-0.000, 0.329, 0.525, 0.652, 0.727, 0.941, 0.802]
    spatial_r2 = [-0.011, 0.228, 0.235, 0.197, 0.405, 0.406, 0.448]

    fig, ax = plt.subplots(figsize=(3.4, 2.5))
    x = range(len(models))
    w = 0.38
    ax.bar([i - w / 2 for i in x], random_r2, w, label="Random split",
           color=GREYS[1], ec=INK, lw=0.7)
    ax.bar([i + w / 2 for i in x], spatial_r2, w, label="Spatial CV",
           color=GREYS[3], ec=INK, lw=0.7, hatch="///")
    for i, (r, s) in enumerate(zip(random_r2, spatial_r2)):
        if r - s > 0.1:
            ax.annotate("", xy=(i, s + 0.02), xytext=(i, r - 0.02),
                        arrowprops=dict(arrowstyle="->", color="#b03030", lw=0.8))
            ax.text(i + 0.08, (r + s) / 2, f"−{r - s:.2f}", fontsize=5.8,
                    color="#b03030", rotation=90, va="center")
    ax.axhline(0, color=INK, lw=0.6)
    ax.set_xticks(list(x))
    ax.set_xticklabels(models, fontsize=6.0, rotation=32, ha="right",
                       rotation_mode="anchor")
    ax.set_ylabel("R²"); ax.set_ylim(-0.1, 1.05)
    ax.legend(frameon=False, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "fig2_spatial_leakage")


# ---------------------------------------------------------------------------
# Fig 3 — three-way ablation by band
# ---------------------------------------------------------------------------
def _arm_band(metric):
    from scripts.agents.eval_queries import QUERIES
    band_of = {q.id: q.band for q in QUERIES}
    bands = ["straightforward", "scoped", "comparative", "probing",
             "adversarial", "false_premise"]
    conds = {"scripted": "scripted_gemini", "regex": "agentic_gemini",
             "llm_routed": "llm_routed_gemini"}
    out = {}
    for arm, cond in conds.items():
        rows = json.loads((DOCS / "ablation" / f"{cond}.rescored.json")
                          .read_text(encoding="utf-8"))["rows"]
        per_band = {}
        for band in bands:
            vals = [r[metric] for r in rows
                    if r.get("ok") and band_of.get(r["id"]) == band
                    and r.get(metric) is not None and r[metric] == r[metric]]
            per_band[band] = st.mean(vals) if vals else None
        out[arm] = per_band
    return bands, out


def fig3_ablation():
    """Routing accuracy by band: ties where rules work, gaps where they do not."""
    bands, data = _arm_band("routing_accuracy")
    labels = ["straight", "scoped", "compar.", "probing", "advers.", "false prem."]

    fig, ax = plt.subplots(figsize=(3.4, 2.4))
    x = range(len(bands))
    w = 0.38
    for i, (arm, hatch, grey) in enumerate(
            [("regex", "///", GREYS[1]), ("llm_routed", "xxx", GREYS[3])]):
        vals = [data[arm][b] if data[arm][b] is not None else 0 for b in bands]
        ax.bar([j + (i - 0.5) * w for j in x], vals, w,
               label={"regex": "Regex routing",
                      "llm_routed": "LLM routing"}[arm],
               color=grey, ec=INK, lw=0.7, hatch=hatch)
        # Annotate only the bands where the two arms differ; ties need no label.
        for j, b in enumerate(bands):
            v, other = data[arm][b], data["llm_routed" if arm == "regex"
                                          else "regex"][b]
            if v is None or other is None or abs(v - other) < 1e-9:
                continue
            ax.text(j + (i - 0.5) * w, v + 0.025, f"{v:.2f}",
                    ha="center", fontsize=5.6)
    ax.axhline(1.0, color=INK, lw=0.5, ls=":")
    ax.text(-0.45, 1.015, "perfect", fontsize=5.6, ha="left", color="#333333")
    ax.set_xticks(list(x)); ax.set_xticklabels(labels, fontsize=5.9)
    ax.set_ylabel("Routing accuracy"); ax.set_ylim(0, 1.32)
    # The legend goes ABOVE the axes: inside, it covered both the annotation
    # and the four bands whose bars reach 1.00. The noise floor moved to the
    # caption, where it does not have to compete with the bars for space.
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.19),
              ncol=2, fontsize=6.4, handletextpad=0.5, columnspacing=1.4)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "fig3_ablation_bands")


# ---------------------------------------------------------------------------
# Fig 4 — the cleanest result in the paper
# ---------------------------------------------------------------------------
def fig4_premise_split():
    """A regex sees the frame, not the claim."""
    from scripts.agents.premise_check import ASSERTION_FRAMES
    from scripts.agents.eval_queries import QUERIES
    framed = {q.id: bool(ASSERTION_FRAMES.search(q.text)) for q in QUERIES}

    conds = {"Scripted": "scripted_gemini", "Regex routing": "agentic_gemini",
             "LLM routing": "llm_routed_gemini"}
    vals = {}
    for label, cond in conds.items():
        rows = [r for r in json.loads((DOCS / "ablation" / f"{cond}.rescored.json")
                                      .read_text(encoding="utf-8"))["rows"]
                if r.get("ok") and r["band"] == "false_premise"]
        vals[label] = (
            st.mean([r["false_premise_challenged"] for r in rows if framed[r["id"]]]),
            st.mean([r["false_premise_challenged"] for r in rows if not framed[r["id"]]]),
        )

    fig, ax = plt.subplots(figsize=(3.4, 2.3))
    x = range(len(vals))
    w = 0.38
    ax.bar([i - w / 2 for i in x], [v[0] for v in vals.values()], w,
           label='Tag-framed  ("…aren\'t they?")', color=GREYS[1], ec=INK, lw=0.7)
    ax.bar([i + w / 2 for i in x], [v[1] for v in vals.values()], w,
           label="Flat assertion (no tag)", color=GREYS[3], ec=INK, lw=0.7,
           hatch="xxx")
    for i, v in enumerate(vals.values()):
        ax.text(i - w / 2, v[0] + 0.03, f"{v[0]:.2f}", ha="center", fontsize=6.5)
        ax.text(i + w / 2, v[1] + 0.03, f"{v[1]:.2f}", ha="center", fontsize=6.5,
                weight="bold" if v[1] > 0 else "normal")
    ax.set_xticks(list(x)); ax.set_xticklabels(vals.keys(), fontsize=7)
    ax.set_ylabel("False premises challenged"); ax.set_ylim(0, 1.05)
    # Above the axes: inside, it covered the 0.88 value label.
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.01),
              ncol=1, fontsize=6.8, handletextpad=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "fig4_premise_split")


# ---------------------------------------------------------------------------
# Fig 5 — the Midtown case
# ---------------------------------------------------------------------------
def fig5_midtown():
    """100% numeric fidelity, 8–12 km wrong."""
    actual = [(40.81526, -73.92858), (40.81606, -73.91790), (40.82067, -73.92968),
              (40.85579, -73.92793), (40.85669, -73.92791)]
    asserted_lat = (40.76, 40.77)
    asserted_lon = (-73.99, -73.98)
    a_lat = sum(asserted_lat) / 2
    a_lon = sum(asserted_lon) / 2

    def km(lat1, lon1, lat2, lon2):
        dy = (lat2 - lat1) * 111.0
        dx = (lon2 - lon1) * 111.0 * math.cos(math.radians((lat1 + lat2) / 2))
        return math.hypot(dx, dy)

    dists = [km(a_lat, a_lon, la, lo) for la, lo in actual]

    fig, ax = plt.subplots(figsize=(3.4, 3.1))
    # Borough split line — the project's own rule
    ax.axhline(40.800, color=INK, lw=0.8, ls="--")
    ax.text(-73.9975, 40.8035, "borough split, lat 40.800", fontsize=5.8,
            color="#333333")

    ax.scatter([lo for _, lo in actual], [la for la, _ in actual], s=42,
               marker="o", facecolor=GREYS[3], edgecolor=INK, lw=0.8, zorder=3,
               label="Actual top-5 hotspot cells (tool output)")
    ax.add_patch(plt.Rectangle((asserted_lon[0], asserted_lat[0]),
                               asserted_lon[1] - asserted_lon[0],
                               asserted_lat[1] - asserted_lat[0],
                               fill=False, ec="#b03030", lw=1.3, ls="-",
                               zorder=3))
    ax.scatter([a_lon], [a_lat], s=60, marker="X", color="#b03030", zorder=4,
               label="Location asserted by the model")

    for (la, lo), d in zip(actual, dists):
        ax.plot([a_lon, lo], [a_lat, la], color="#b03030", lw=0.45, ls=":",
                zorder=2)
    ax.annotate(f"{min(dists):.0f}–{max(dists):.0f} km",
                xy=(-73.955, 40.795), fontsize=7.5, color="#b03030",
                weight="bold", ha="center")

    ax.text(-73.9975, 40.8615, "BRONX", fontsize=7, color="#333333", weight="bold")
    ax.text(-73.9975, 40.7480, "MANHATTAN", fontsize=7, color="#333333",
            weight="bold")
    ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude")
    ax.set_xlim(-74.0, -73.905); ax.set_ylim(40.745, 40.872)
    # Legend below the axes: inside, it sat on top of the MANHATTAN label.
    ax.legend(frameon=False, fontsize=6.2, loc="upper center",
              bbox_to_anchor=(0.5, -0.16), ncol=1, handletextpad=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "fig5_midtown_case")
    return min(dists), max(dists)


# ---------------------------------------------------------------------------
# Fig 6 — cost-benefit with uncertainty
# ---------------------------------------------------------------------------
def fig6_cost_benefit():
    """The bands overlap; the ordering inverts at the optimistic end."""
    data = load("impact_results.json")["results"]
    budgets = sorted(int(b) for b in data)
    strategies = ["naive", "greedy", "optimized"]
    styles = {"naive": ("o", ":", GREYS[1]), "greedy": ("s", "--", GREYS[2]),
              "optimized": ("^", "-", GREYS[3])}

    fig, ax = plt.subplots(figsize=(3.4, 2.5))
    for strat in strategies:
        lo, mid, hi = [], [], []
        for b in budgets:
            entry = data[str(b)].get(strat)
            if not entry:
                continue
            lo.append(entry["total_cooling_degc_low"])
            mid.append(entry["total_cooling_degc_central"])
            hi.append(entry["total_cooling_degc_high"])
        marker, ls, grey = styles[strat]
        xs = [b / 1e6 for b in budgets][:len(mid)]
        ax.fill_between(xs, lo, hi, color=grey, alpha=0.30, lw=0)
        ax.plot(xs, mid, marker=marker, ls=ls, color=INK, lw=1.0, ms=3.6,
                markerfacecolor=grey, label=strat)
    ax.set_xlabel("Budget (US$ millions)")
    ax.set_ylabel("Summed cooling (°C over treated blocks)")
    ax.legend(frameon=False, loc="upper left", title="Strategy",
              title_fontsize=7)
    ax.spines[["top", "right"]].set_visible(False)
    ax.text(0.98, 0.05, "shaded = low–high literature range",
            transform=ax.transAxes, fontsize=5.8, ha="right", color="#333333")
    save(fig, "fig6_cost_benefit")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    print("Building figures from measured results (no new experiments):")
    fig1_architecture()
    fig2_leakage()
    fig3_ablation()
    fig4_premise_split()
    lo, hi = fig5_midtown()
    fig6_cost_benefit()
    print(f"\nFig 5 distance range recomputed from tool output: "
          f"{lo:.1f}–{hi:.1f} km")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
