"""Phase 8 analysis: noise floor first, then differences, then per band.

The order matters. With a nondeterministic backend, the first question is not
"which arm won" but "how much does an arm differ from *itself*". Any
agentic-vs-scripted gap smaller than that is not a result, and this module
refuses to call one.

Units of analysis, stated plainly because it is easy to get wrong:

* **Repeats measure noise.** The 3 repeats of a (condition, query) cell are the
  same question asked the same way; their spread is measurement error, not
  evidence about the arms.
* **Queries are the sample.** With 20 fixed queries the between-arm comparison
  has n=20, not n=60. Treating repeats as independent observations would inflate
  the apparent precision threefold for free.

No p-values. 20 queries chosen by hand is not a random sample of planner
questions, so a significance test would answer a question nobody asked. Effect
sizes and spreads are reported instead.

Usage
-----
    python -m scripts.ablation.analysis                 # full report tables
    python -m scripts.ablation.analysis --backend gemini
"""

from __future__ import annotations

import argparse
import json
import math
import statistics as st
from collections import defaultdict

from scripts.agents import config as cfg
from scripts.agents.eval_queries import QUERIES

IN_DIR = cfg.REPO_ROOT / "docs" / "ablation"
BANDS = ["straightforward", "scoped", "comparative", "probing", "adversarial",
         "false_premise"]

# Condition prefix -> the name used in the report. "agentic" is called what its
# routing actually is, because Phase 8's own limitation was that calling regex
# routing "agentic" overstates it.
ARMS = {"agentic": "regex", "scripted": "scripted", "llm_routed": "llm_routed"}
ARM_ORDER = ["scripted", "agentic", "llm_routed"]

# metric key -> (label, higher_is_better, source)
METRICS = {
    "scope_fidelity":       ("Scope fidelity", True, "row"),
    "query_answered":       ("Query answered", True, "row"),
    "numeric_fidelity_pct": ("Numeric fidelity %", True, "row"),
    "refusal":              ("Refusal (lenient)", True, "row"),
    "refusal_targeted":     ("Refusal (targeted)", True, "detail"),
    "semantic_misplacement": ("Semantic misplacement", False, "row"),
    "false_premise_challenged": ("False premise challenged", True, "row"),
    "routing_accuracy":     ("Routing accuracy", True, "row"),
    "completeness":         ("Sections with prose", True, "row"),
    "sections_non_empty":   ("Sections non-empty", True, "detail"),
    "citations":            ("Citations", True, "row"),
    "tool_calls":           ("Tool calls", None, "row"),
    "numbers_checked":      ("Numbers judged", None, "row"),
    "wall_ms":              ("Latency ms", False, "row"),
    "cost_usd":             ("Cost $", False, "row"),
}

# Whether a condition is *reproducible* is a question about what it wrote, not
# about how long it took. Wall-clock and cost jitter on every run of every
# condition, including the deterministic ones, and counting that as output
# variation would report the template arms as "not reproducible" when their
# briefings are byte-identical.
PERFORMANCE_METRICS = {"wall_ms", "cost_usd"}
OUTPUT_METRICS = [k for k in METRICS if k not in PERFORMANCE_METRICS]


def load() -> dict[str, dict]:
    """Condition results, preferring the rescored copy when one exists.

    Conditions run sequentially over about an hour, so a metric corrected
    part-way through would score early and late conditions by different rules
    and the arm contrast would quietly absorb the difference. `rescore.py`
    re-applies one code version to every stored output; if it has been run, its
    results are the ones analysed.
    """
    out = {}
    for path in sorted(IN_DIR.glob("*.json")):
        if path.name.endswith(".rescored.json") or \
                path.stem.startswith(("analysis", "semantic_probe")):
            continue
        payload = json.loads(path.read_text(encoding="utf-8"))

        rescored = path.with_name(path.stem + ".rescored.json")
        if rescored.exists():
            # A rescored copy written before the raw results were regenerated is
            # stale, and silently preferring it would report an old condition's
            # metrics against a new condition's data. Ignore it and say so.
            if rescored.stat().st_mtime < path.stat().st_mtime:
                print(f"<!-- WARNING: {rescored.name} is older than {path.name}; "
                      f"ignoring it. Re-run scripts.ablation.rescore. -->")
            else:
                payload = json.loads(rescored.read_text(encoding="utf-8"))
        out[path.stem] = payload
    return out


def metric_value(row: dict, key: str):
    label, _, source = METRICS[key]
    if source == "row":
        value = row.get(key)
    else:
        value = (row.get("metric_detail", {}).get(key) or {}).get("value")
    if value is None:
        return None
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(value) else value


def cells(run: dict, key: str) -> dict[str, list[float]]:
    """(query id) -> values across repeats, dropping non-applicable cells."""
    out: dict[str, list[float]] = defaultdict(list)
    for row in run["rows"]:
        if not row.get("ok"):
            continue
        value = metric_value(row, key)
        if value is not None:
            out[row["id"]].append(value)
    return out


def noise_floor(runs: dict[str, dict], key: str) -> dict:
    """How much does a condition differ from itself across repeats?"""
    spreads, per_condition = [], {}
    for name, run in runs.items():
        this = [max(v) - min(v) for v in cells(run, key).values() if len(v) > 1]
        if this:
            per_condition[name] = {
                "mean_spread": round(st.mean(this), 4),
                "max_spread": round(max(this), 4),
                "cells_varying": sum(1 for s in this if s > 1e-9),
                "cells": len(this),
            }
            spreads += this
    if not spreads:
        return {"mean": 0.0, "max": 0.0, "per_condition": per_condition}
    return {"mean": round(st.mean(spreads), 4), "max": round(max(spreads), 4),
            "per_condition": per_condition}


def query_means(run: dict, key: str) -> dict[str, float]:
    return {qid: st.mean(vals) for qid, vals in cells(run, key).items()}


def contrast(runs: dict, key: str, backend: str, band: str | None = None,
             arm_a: str = "agentic", arm_b: str = "scripted") -> dict | None:
    """arm_a minus arm_b at one backend, with the query as the unit."""
    agentic, scripted = f"{arm_a}_{backend}", f"{arm_b}_{backend}"
    if agentic not in runs or scripted not in runs:
        return None

    band_of = {q.id: q.band for q in QUERIES}
    a, s = query_means(runs[agentic], key), query_means(runs[scripted], key)
    shared = [q for q in a if q in s and (band is None or band_of.get(q) == band)]
    if not shared:
        return None

    diffs = [a[q] - s[q] for q in shared]
    floor = noise_floor(runs, key)["max"]
    decisive = [q for q, d in zip(shared, diffs) if abs(d) > max(floor, 1e-9)]

    # Effect size against within-cell noise. With 3 repeats the pooled SD is
    # coarse, so it is reported as context for the difference, not as a test.
    pooled = []
    for name in (agentic, scripted):
        for vals in cells(runs[name], key).values():
            if len(vals) > 1:
                pooled.append(st.pstdev(vals))
    sd = st.mean(pooled) if pooled else 0.0

    return {
        "metric": key, "backend": backend, "band": band or "all",
        "arm_a": ARMS.get(arm_a, arm_a), "arm_b": ARMS.get(arm_b, arm_b),
        "n_queries": len(shared),
        "agentic_mean": round(st.mean(a[q] for q in shared), 4),
        "scripted_mean": round(st.mean(s[q] for q in shared), 4),
        "mean_diff": round(st.mean(diffs), 4),
        "queries_agentic_better": sum(1 for d in diffs if d > 1e-9),
        "queries_scripted_better": sum(1 for d in diffs if d < -1e-9),
        "queries_tied": sum(1 for d in diffs if abs(d) <= 1e-9),
        "noise_floor_max": round(floor, 4),
        "clears_noise_floor": abs(st.mean(diffs)) > max(floor, 1e-9),
        "queries_clearing_floor": len(decisive),
        "within_cell_sd": round(sd, 4),
        "effect_vs_noise": (round(abs(st.mean(diffs)) / sd, 2)
                            if sd > 1e-9 else None),
    }


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------
def fmt(value: float | None, key: str) -> str:
    if value is None:
        return "—"
    if key in ("wall_ms",):
        return f"{value/1000:.1f}s"
    if key == "cost_usd":
        return f"${value:.4f}"
    if key in ("tool_calls", "numbers_checked", "citations"):
        return f"{value:.1f}"
    if key == "numeric_fidelity_pct":
        return f"{value:.1f}%"
    return f"{value:.2f}"


def table_noise(runs: dict) -> str:
    lines = ["| Metric | Mean spread across repeats | Max | Cells that varied |",
             "|---|---|---|---|"]
    for key, (label, _, _) in METRICS.items():
        floor = noise_floor(runs, key)
        varied = sum(c["cells_varying"] for c in floor["per_condition"].values())
        total = sum(c["cells"] for c in floor["per_condition"].values())
        lines.append(f"| {label} | {floor['mean']:.4f} | {floor['max']:.4f} | "
                     f"{varied}/{total} |")
    return "\n".join(lines)


def table_determinism(runs: dict) -> str:
    lines = ["| Condition | Output cells | Cells varying across repeats | Verdict |",
             "|---|---|---|---|"]
    for name, run in sorted(runs.items()):
        varied, total = 0, 0
        for key in OUTPUT_METRICS:
            for vals in cells(run, key).values():
                if len(vals) > 1:
                    total += 1
                    varied += (max(vals) - min(vals)) > 1e-9
        verdict = "reproducible" if varied == 0 else "not reproducible"
        lines.append(f"| `{name}` | {total} | {varied} | **{verdict}** |")
    return "\n".join(lines)


def table_headline(runs: dict, backend: str) -> str:
    lines = [f"| Metric | Agentic | Scripted | Difference | Clears noise floor? |",
             "|---|---|---|---|---|"]
    for key, (label, better, _) in METRICS.items():
        result = contrast(runs, key, backend)
        if not result:
            continue
        arrow = ""
        if better is not None and abs(result["mean_diff"]) > 1e-9:
            good = (result["mean_diff"] > 0) == better
            arrow = " ✓" if good else " ✗"
        lines.append(
            f"| {label} | {fmt(result['agentic_mean'], key)} | "
            f"{fmt(result['scripted_mean'], key)} | "
            f"{result['mean_diff']:+.4f}{arrow} | "
            f"{'**yes**' if result['clears_noise_floor'] else 'no'} |")
    return "\n".join(lines)


def framed_split() -> dict[str, list[str]]:
    """The false-premise band split by whether a regex can see the assertion.

    This is the comparison that tests whether model routing detects more than
    pattern matching. On the tag-framed half ("aren't they?") a regular
    expression fires, so both routed arms should handle it; on the flat half
    ("Focus our budget on Midtown, that is where the heat is.") only something
    reading for meaning can. Reporting the band as one number would average the
    discriminating cases away.
    """
    from scripts.agents.premise_check import ASSERTION_FRAMES
    framed, flat = [], []
    for query in QUERIES:
        if query.band != "false_premise":
            continue
        (framed if ASSERTION_FRAMES.search(query.text) else flat).append(query.id)
    return {"tag-framed": framed, "flat assertion": flat}


def table_premise_split(runs: dict, key: str, backend: str) -> str:
    """Per arm, the false-premise band split into what regex can and cannot see."""
    groups = framed_split()
    present = [a for a in ARM_ORDER if f"{a}_{backend}" in runs]
    label = METRICS[key][0]
    lines = [f"**{label}** — false-premise band, `{backend}` backend, split by phrasing",
             "", "| Sub-band | Queries | " + " | ".join(ARMS[a] for a in present) + " |",
             "|---|---|" + "---|" * len(present)]
    for name, ids in groups.items():
        cells = []
        for arm in present:
            vals = [st.mean(v) for qid, v in
                    cells_for(runs[f"{arm}_{backend}"], key).items() if qid in ids]
            cells.append(fmt(st.mean(vals), key) if vals else "—")
        lines.append(f"| {name} | {len(ids)} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def cells_for(run: dict, key: str) -> dict[str, list[float]]:
    return cells(run, key)


def table_three_way(runs: dict, key: str, backend: str) -> str:
    """All three arms side by side, per band, with the query as the unit."""
    label = METRICS[key][0]
    present = [a for a in ARM_ORDER if f"{a}_{backend}" in runs]
    header = " | ".join(ARMS[a] for a in present)
    lines = [f"**{label}** — `{backend}` backend",
             "", f"| Band | {header} | best |", "|---|" + "---|" * (len(present) + 1)]
    for band in BANDS:
        cells_out, values = [], {}
        for arm in present:
            result = contrast(runs, key, backend, band, arm, arm)
            if not result:
                cells_out.append("—")
                continue
            values[ARMS[arm]] = result["agentic_mean"]
            cells_out.append(fmt(result["agentic_mean"], key))
        if not values:
            lines.append(f"| {band} | " + " | ".join(cells_out) + " | — |")
            continue
        better = METRICS[key][1]
        if better is None:
            best = "—"
        else:
            pick = max(values, key=values.get) if better else min(values, key=values.get)
            spread = max(values.values()) - min(values.values())
            best = f"**{pick}**" if spread > 1e-9 else "tie"
        lines.append(f"| {band} | " + " | ".join(cells_out) + f" | {best} |")
    return "\n".join(lines)


def table_by_band(runs: dict, key: str, backend: str) -> str:
    label = METRICS[key][0]
    lines = [f"**{label}** — `{backend}` backend, per band",
             "", "| Band | Agentic | Scripted | Diff | Queries better / tied / worse |",
             "|---|---|---|---|---|"]
    for band in BANDS:
        result = contrast(runs, key, backend, band)
        if not result:
            lines.append(f"| {band} | — | — | — | not applicable |")
            continue
        lines.append(
            f"| {band} | {fmt(result['agentic_mean'], key)} | "
            f"{fmt(result['scripted_mean'], key)} | {result['mean_diff']:+.3f} | "
            f"{result['queries_agentic_better']} / {result['queries_tied']} / "
            f"{result['queries_scripted_better']} |")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", default="gemini")
    args = parser.parse_args()

    runs = load()
    if not runs:
        print("No ablation results in docs/ablation/. Run run_ablation first.")
        return 1

    print("## Conditions\n")
    print("| Condition | Arm | Backend | Queries | Repeats | Rows OK |")
    print("|---|---|---|---|---|---|")
    for name, run in sorted(runs.items()):
        ok = sum(1 for r in run["rows"] if r.get("ok"))
        print(f"| `{name}` | {run['arm']} | {run['provider']}"
              f"{' (thinking off)' if run.get('provider_env') else ''} | "
              f"{run['n_queries']} | {run['repeats']} | {ok}/{len(run['rows'])} |")

    print("\n\n## Reproducibility\n")
    print(table_determinism(runs))

    print("\n\n## Noise floor — how much a condition differs from itself\n")
    print(table_noise(runs))

    for backend in ("gemini", "template"):
        if f"agentic_{backend}" not in runs:
            continue
        print(f"\n\n## Headline contrast — `{backend}` backend\n")
        print(table_headline(runs, backend))

    for backend in ("gemini", "template"):
        if f"agentic_{backend}" not in runs:
            continue
        print(f"\n\n## Three-way comparison — `{backend}` backend\n")
        for key in ("scope_fidelity", "false_premise_challenged",
                    "routing_accuracy", "query_answered", "refusal_targeted",
                    "numeric_fidelity_pct", "tool_calls", "wall_ms", "cost_usd"):
            print(f"\n{table_three_way(runs, key, backend)}\n")

    for backend in ("gemini", "template"):
        if f"llm_routed_{backend}" not in runs:
            continue
        print(f"\n\n## False premise: what a regex can and cannot see — `{backend}`\n")
        for key in ("false_premise_challenged", "routing_accuracy"):
            print(f"\n{table_premise_split(runs, key, backend)}\n")

    print(f"\n\n## Pairwise per band — `{args.backend}` backend\n")
    for key in ("scope_fidelity", "query_answered", "refusal_targeted",
                "numeric_fidelity_pct", "tool_calls", "completeness"):
        print(f"\n{table_by_band(runs, key, args.backend)}\n")

    out = IN_DIR / "analysis_summary.json"
    payload = {
        "noise_floor": {k: noise_floor(runs, k) for k in METRICS},
        "contrasts": {
            f"{backend}:{key}:{band or 'all'}": contrast(runs, key, backend, band)
            for backend in ("gemini", "template")
            for key in METRICS
            for band in [None] + BANDS
            if contrast(runs, key, backend, band)
        },
        "premise_split": framed_split(),
        "three_way": {
            f"{backend}:{key}:{band or 'all'}:{ARMS[arm]}":
                contrast(runs, key, backend, band, arm, arm)
            for backend in ("gemini", "template")
            for key in METRICS
            for band in [None] + BANDS
            for arm in ARM_ORDER
            if contrast(runs, key, backend, band, arm, arm)
        },
    }
    out.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    print(f"\n\nWrote {out.relative_to(cfg.REPO_ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
