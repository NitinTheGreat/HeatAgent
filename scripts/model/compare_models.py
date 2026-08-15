"""Put every model on one table, under one protocol, with honest error bars.

Reads the Phase 3 baselines from `docs/model_results.json` and the Phase 4 deep
models from `docs/deep_results.json`, and emits `docs/model_comparison.json` plus
a bar chart with fold-to-fold error bars.

**The rule this file enforces.** Five folds is not many. The spread of a model's
R2 across those folds is routinely larger than the gap between two models' means,
and in that situation the ranking is noise wearing a result's clothing. So the
comparison computes a noise floor — the pooled fold-to-fold standard deviation —
and refuses to call a winner on any difference smaller than it. Saying "these are
tied at this data scale" is a finding, not a failure to produce one.

Usage
-----
    python -m scripts.model.compare_models
"""

from __future__ import annotations

import json

import numpy as np

from . import config as cfg

DISPLAY_NAMES = {
    "mean": "Mean predictor",
    "linear": "Linear regression",
    "rf": "Random forest",
    "xgboost": "XGBoost (Phase 3 baseline)",
    "cnn_image": "CNN (image patches)",
    "cnn_hybrid": "CNN + tabular (hybrid)",
    "gnn": "GraphSAGE (spatial graph)",
}

BASELINE = "xgboost"


def _load() -> dict:
    if not cfg.RESULTS_JSON.exists():
        raise SystemExit(f"{cfg.RESULTS_JSON} not found — run "
                         "`python -m scripts.model.train_baseline` first.")
    phase3 = json.loads(cfg.RESULTS_JSON.read_text(encoding="utf-8"))

    deep = {}
    if cfg.DEEP_RESULTS_JSON.exists():
        deep = json.loads(cfg.DEEP_RESULTS_JSON.read_text(encoding="utf-8"))

    rows: dict[str, dict] = {}

    for name, scores in phase3["results"].items():
        rows[name] = {
            "display": DISPLAY_NAMES.get(name, name),
            "phase": 3,
            "spatial": scores.get("spatial"),
            "random": scores.get("random"),
            "holdout": scores.get("spatial_holdout"),
            "params": None,
            "train_seconds": None,
            "device": "cpu",
        }
    # Phase 3 recorded one total runtime rather than per model.
    rows["xgboost"]["train_seconds"] = phase3.get("runtime_s")

    for name, payload in deep.items():
        results = payload.get("results", {})
        rows[name] = {
            "display": DISPLAY_NAMES.get(name, name),
            "phase": 4,
            "spatial": results.get("spatial"),
            "random": results.get("random"),
            "holdout": results.get("spatial_holdout"),
            "params": payload.get("params"),
            "train_seconds": payload.get("train_seconds"),
            "device": payload.get("device"),
            "backend": payload.get("backend"),
            "vram": payload.get("vram"),
            "severed_holdout": results.get("spatial_holdout_severed"),
        }

    return {"rows": rows, "target_std": phase3["data"]["target_std"],
            "phase3_meta": {k: phase3[k] for k in ("data", "blocking", "holdout_points")}}


def _fold_spread(rows: dict) -> float:
    """Pooled fold-to-fold R2 standard deviation — the noise floor."""
    spreads = [r["spatial"].get("r2_std") for r in rows.values()
               if r.get("spatial") and r["spatial"].get("r2_std") is not None
               and r["spatial"].get("r2_mean", 0) > 0]
    return float(np.mean(spreads)) if spreads else 0.0


def chart(rows: dict, out_png) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    order = [k for k in ("mean", "linear", "rf", "xgboost",
                         "cnn_image", "cnn_hybrid", "gnn") if k in rows]
    labels = [rows[k]["display"] for k in order]
    spatial = [rows[k]["spatial"]["r2"] if rows[k].get("spatial") else np.nan for k in order]
    errors = [rows[k]["spatial"].get("r2_std", 0) or 0 for k in order]
    random = [rows[k]["random"]["r2"] if rows[k].get("random") else np.nan for k in order]

    x = np.arange(len(order))
    width = 0.38

    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=140)
    ax.bar(x - width / 2, random, width, label="Random split (flattering — leaks)",
           color="#c9d4e0", edgecolor="none")
    ax.bar(x + width / 2, spatial, width, yerr=errors, capsize=4,
           label="Spatial blocks (honest)", color="#2166ac", edgecolor="none",
           error_kw={"ecolor": "#0e1117", "elinewidth": 1.1})

    baseline_r2 = rows[BASELINE]["spatial"]["r2"]
    ax.axhline(baseline_r2, color="#d1372a", linestyle="--", linewidth=1.3, zorder=0)
    ax.text(len(order) - 0.4, baseline_r2 + 0.015,
            f"XGBoost baseline  R² = {baseline_r2:.3f}",
            color="#d1372a", fontsize=9, ha="right")

    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=18, ha="right", fontsize=9)
    ax.set_ylabel("R² (higher is better)", fontsize=10)
    ax.set_title("Model comparison on the UHI Index\n"
                 "error bars are the spread across the five spatial folds",
                 fontsize=12, loc="left", pad=12)
    ax.legend(fontsize=9, frameon=False, loc="upper left")
    ax.grid(axis="y", color="#e9ebee", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.axhline(0, color="#4a5058", linewidth=0.8)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(colors="#4a5058", labelsize=9, length=0)

    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> int:
    loaded = _load()
    rows = loaded["rows"]
    target_std = loaded["target_std"]
    noise_floor = _fold_spread(rows)

    print(f"Target std {target_std:.6f} — errors below are also given as a "
          f"percentage of it\n")

    header = (f"{'model':<28s} {'spatial R2':>11s} {'±fold':>7s} {'spatial RMSE':>13s} "
              f"{'%std':>6s} {'holdout R2':>11s} {'random R2':>10s} {'params':>10s} "
              f"{'train s':>8s}")
    print(header)
    print("-" * len(header))

    order = [k for k in ("mean", "linear", "rf", "xgboost",
                         "cnn_image", "cnn_hybrid", "gnn") if k in rows]
    nan = float("nan")
    for key in order:
        row = rows[key]
        s, h, r = row.get("spatial"), row.get("holdout"), row.get("random")
        params = f"{row['params']:,}" if row.get("params") else "-"
        seconds = f"{row['train_seconds']:.0f}" if row.get("train_seconds") else "-"
        # Phase 3 only scored the holdout for the headline model, so the other
        # baselines legitimately have no number here. Show that, don't print nan.
        holdout = f"{h['r2']:.4f}" if h else "-"
        print(f"{row['display']:<28s} "
              f"{(s['r2'] if s else nan):>11.4f} "
              f"{(s.get('r2_std', 0) if s else 0):>7.4f} "
              f"{(s['rmse'] if s else nan):>13.6f} "
              f"{(s['rmse_pct_of_std'] if s else nan):>5.1f}% "
              f"{holdout:>11s} "
              f"{(r['r2'] if r else nan):>10.4f} "
              f"{params:>10s} {seconds:>8s}")

    # ---- verdict ----------------------------------------------------------
    baseline = rows[BASELINE]
    base_hold = baseline["holdout"]["r2"]
    base_spatial = baseline["spatial"]["r2"]

    print(f"\nNoise floor (mean fold-to-fold R2 spread): ±{noise_floor:.4f}")
    print(f"A difference smaller than that is not a result.\n")

    # Two tests, and they can disagree. The held-out neighbourhoods are one
    # contiguous draw with no error bar; spatial CV is five draws and is the
    # better-powered estimate. Switching a downstream model is not free, so the
    # bar is winning on the single-draw test *and* not losing on the averaged
    # one. A model that wins one and loses the other is a tie, and saying so is
    # the result — picking whichever test flatters the newer model is not.
    contenders = {k: v for k, v in rows.items() if v["phase"] == 4 and v.get("holdout")}
    verdict_rows = []
    for key, row in contenders.items():
        delta_hold = row["holdout"]["r2"] - base_hold
        delta_spatial = row["spatial"]["r2"] - base_spatial
        beats_holdout = delta_hold > noise_floor
        wins_spatial = delta_spatial > 0
        verdict_rows.append({
            "model": key, "display": row["display"],
            "holdout_r2": row["holdout"]["r2"], "delta_holdout_r2": delta_hold,
            "spatial_r2": row["spatial"]["r2"], "delta_spatial_r2": delta_spatial,
            "spatial_r2_std": row["spatial"].get("r2_std"),
            "beats_holdout_beyond_noise": bool(beats_holdout),
            "also_better_on_spatial_cv": bool(wins_spatial),
            "clear_win": bool(beats_holdout and wins_spatial),
        })
        if beats_holdout and wins_spatial:
            status = "CLEAR WIN — better on both tests"
        elif beats_holdout:
            status = "MIXED — wins the holdout, loses the 5-fold average"
        else:
            status = "within noise of / below baseline"
        print(f"  {row['display']:<28s} holdout {row['holdout']['r2']:+.4f} "
              f"({delta_hold:+.4f})  spatial {row['spatial']['r2']:+.4f} "
              f"({delta_spatial:+.4f})  ->  {status}")

    winners = [v for v in verdict_rows if v["clear_win"]]
    mixed = [v for v in verdict_rows if v["beats_holdout_beyond_noise"] and not v["clear_win"]]

    if winners:
        best = max(winners, key=lambda v: v["holdout_r2"])
        verdict = (f"{best['display']} beats XGBoost on held-out neighbourhoods by "
                   f"{best['delta_holdout_r2']:+.4f} R2 (beyond the ±{noise_floor:.4f} "
                   f"fold-to-fold noise) and is also ahead on the 5-fold spatial average. "
                   f"Recommend switching the downstream model for Phases 5-7.")
        recommended = best["model"]
    elif mixed:
        best = max(mixed, key=lambda v: v["delta_holdout_r2"])
        verdict = (
            f"Mixed evidence. {best['display']} beats XGBoost on the held-out "
            f"neighbourhoods by {best['delta_holdout_r2']:+.4f} R2, which does exceed the "
            f"±{noise_floor:.4f} fold-to-fold noise — but on the 5-fold spatial average, "
            f"the better-powered estimate, it is {abs(best['delta_spatial_r2']):.4f} R2 "
            f"BEHIND, and its fold spread (±{best['spatial_r2_std']:.4f}) is roughly twice "
            f"XGBoost's. One contiguous holdout draw carries no error bar of its own, so a "
            f"single-draw win that the averaged estimate contradicts is not enough to "
            f"justify switching. XGBoost remains the working model for Phases 5-7, and "
            f"{best['display']} is a genuine contender worth re-testing against repeated "
            f"holdout draws before any switch.")
        recommended = BASELINE
    else:
        verdict = (f"No deep model beats XGBoost on held-out neighbourhoods by more than "
                   f"the ±{noise_floor:.4f} fold-to-fold noise. The added complexity is "
                   f"not justified at this data scale. XGBoost remains the working model "
                   f"for Phases 5-7.")
        recommended = BASELINE

    print(f"\nVERDICT: {verdict}")

    payload = {
        "target_std": target_std,
        "noise_floor_r2": noise_floor,
        "baseline": BASELINE,
        "recommended_downstream_model": recommended,
        "verdict": verdict,
        "models": rows,
        "comparisons": verdict_rows,
        "protocol": loaded["phase3_meta"],
    }
    cfg.COMPARISON_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    chart(rows, cfg.COMPARISON_PNG)
    print(f"\nWrote {cfg.COMPARISON_JSON.relative_to(cfg.REPO_ROOT).as_posix()} and "
          f"{cfg.COMPARISON_PNG.relative_to(cfg.REPO_ROOT).as_posix()}")

    export_for_dashboard(payload)
    return 0


def export_for_dashboard(payload: dict) -> None:
    """Write the comparison and each model's out-of-fold predictions for the web page."""
    import pandas as pd

    cfg.WEB_LAYERS_DIR.mkdir(parents=True, exist_ok=True)

    # Trim the payload: the page needs headline numbers, not every fold detail.
    slim = {
        "noise_floor_r2": payload["noise_floor_r2"],
        "verdict": payload["verdict"],
        "recommended_downstream_model": payload["recommended_downstream_model"],
        "baseline": payload["baseline"],
        "target_std": payload["target_std"],
        "models": {},
    }
    for key, row in payload["models"].items():
        if not row.get("spatial"):
            continue
        slim["models"][key] = {
            "display": row["display"],
            "phase": row["phase"],
            "spatial_r2": row["spatial"]["r2"],
            "spatial_r2_std": row["spatial"].get("r2_std", 0.0),
            "spatial_rmse": row["spatial"]["rmse"],
            "spatial_rmse_pct": row["spatial"]["rmse_pct_of_std"],
            "random_r2": row["random"]["r2"] if row.get("random") else None,
            "holdout_r2": row["holdout"]["r2"] if row.get("holdout") else None,
            "params": row.get("params"),
            "train_seconds": row.get("train_seconds"),
        }
    (cfg.WEB_LAYERS_DIR / "model_comparison.json").write_text(
        json.dumps(slim, indent=1), encoding="utf-8")

    # Per-model out-of-fold predictions, so the error map can switch models.
    truth = pd.read_csv(cfg.POINT_PREDICTIONS_CSV)
    exported = []
    sources = {"xgboost": truth["predicted"].to_numpy()}
    for key, filename in (("cnn_image", "oof_image.npy"),
                          ("cnn_hybrid", "oof_hybrid.npy"),
                          ("gnn", "oof_gnn.npy")):
        path = cfg.PATCHES_DIR / filename
        if path.exists():
            values = np.load(path)
            if len(values) == len(truth):
                sources[key] = values

    for key, predicted in sources.items():
        rows_out = [
            {"lat": round(float(a), 6), "lon": round(float(b), 6),
             "a": round(float(c), 4), "p": round(float(d), 4)}
            for a, b, c, d in zip(truth["Latitude"], truth["Longitude"],
                                  truth[cfg.TARGET], predicted)
            if np.isfinite(d)
        ]
        out = cfg.WEB_LAYERS_DIR / f"point_predictions_{key}.json"
        out.write_text(json.dumps(rows_out, separators=(",", ":")), encoding="utf-8")
        exported.append(f"{key} ({len(rows_out):,})")

    print(f"Dashboard data: model_comparison.json + point predictions for "
          f"{', '.join(exported)}")


if __name__ == "__main__":
    raise SystemExit(main())
