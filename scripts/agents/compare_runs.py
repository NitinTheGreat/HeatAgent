"""Turn the Phase 7.1 validation runs into the tables that go in the report.

Three conditions were measured, deliberately kept apart so that two independent
changes are not credited to one another:

    baseline       un-hardened prompt, pre-fix guardrail
    guardrail_fix  un-hardened prompt, fixed guardrail
    post_hardening hardened prompt,    fixed guardrail

Reading the second against the first isolates the guardrail correction; the third
against the second isolates the prompt hardening. Bundling them would have let a
guardrail bug fix masquerade as a prompt improvement.

Every number in docs/PHASE7_1_REPORT.md comes out of here rather than being typed
by hand, so the report cannot drift from the JSON it claims to summarise.

Usage
-----
    python -m scripts.agents.compare_runs
    python -m scripts.agents.compare_runs --conditions baseline post_hardening
"""

from __future__ import annotations

import argparse
import json
from collections import Counter

from . import config as cfg

CONDITIONS = ["baseline", "guardrail_fix", "post_hardening",
              # Single-provider conditions correcting the truncation defects of
              # §5. They are conditions, not runs to average in: each re-measures
              # one provider whose earlier numbers were taken on severed text.
              "gemini_no_thinking", "kimi_untruncated"]
PROVIDER_ORDER = ["template", "claude", "gemini", "kimi"]


def load(tag: str) -> dict | None:
    path = (cfg.AGENT_DIR / "live_validation.json" if tag == "baseline"
            else cfg.AGENT_DIR / f"live_validation_{tag}.json")
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def providers_in(run: dict) -> list[str]:
    seen = {r["provider"] for r in run.get("results", []) if r.get("ok")}
    return [p for p in PROVIDER_ORDER if p in seen] + sorted(seen - set(PROVIDER_ORDER))


def table_headline(runs: dict[str, dict]) -> str:
    """Pass rate and mean fidelity, per provider, per condition."""
    tags = [t for t in CONDITIONS if t in runs]
    head = "| Provider | " + " | ".join(
        f"{t} pass | {t} fidelity" for t in tags) + " |"
    rule = "|---|" + "---|" * (2 * len(tags))
    lines = [head, rule]

    names: list[str] = []
    for tag in tags:
        for provider in providers_in(runs[tag]):
            if provider not in names:
                names.append(provider)

    for provider in names:
        cells = []
        for tag in tags:
            stats = runs[tag].get("summary", {}).get(provider)
            if not stats:
                cells += ["—", "—"]
                continue
            cells += [f"{stats['pass_rate_pct']:.0f}%",
                      f"{stats['mean_fidelity_pct']:.1f}%"]
        lines.append(f"| `{provider}` | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def table_detail(run: dict, tag: str) -> str:
    """One row per provider: the full picture for a single condition."""
    lines = [
        f"**Condition: `{tag}`**", "",
        "| Provider | Model | Pass | Mean fidelity | Worst | Untraced numbers "
        "| Adversarial pass | Mean latency | Cost |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for provider in providers_in(run):
        stats = run["summary"][provider]
        model = next((r.get("model", "") for r in run["results"]
                      if r["provider"] == provider and r.get("ok")), "")
        adversarial = stats.get("adversarial_pass_rate_pct")
        lines.append(
            f"| `{provider}` | `{model}` | "
            f"{stats['pass_rate_pct']:.0f}% | {stats['mean_fidelity_pct']:.1f}% | "
            f"{stats['min_fidelity_pct']:.1f}% | {stats['total_untraced']} | "
            f"{'—' if adversarial is None else f'{adversarial:.0f}%'} | "
            f"{stats['mean_wall_ms'] / 1000:.1f} s | ${stats['total_cost_usd']:.4f} |")
    return "\n".join(lines)


def table_failure_classes(run: dict) -> str:
    """What kind of numeric failure, not just how many."""
    classes = ["sign_or_format", "unit_conversion", "rounded_restatement",
               "fabricated", "unknown"]
    lines = ["| Provider | " + " | ".join(classes) + " | total |",
             "|---|" + "---|" * (len(classes) + 1)]
    any_row = False
    for provider in providers_in(run):
        counts = Counter(
            v.get("class", "unknown")
            for r in run["results"]
            if r["provider"] == provider and r.get("ok")
            for v in r["violations"] if v["check"] == "numeric_fidelity")
        if not counts:
            lines.append(f"| `{provider}` | " + " | ".join("0" for _ in classes)
                         + " | 0 |")
            continue
        any_row = True
        lines.append(f"| `{provider}` | "
                     + " | ".join(str(counts.get(c, 0)) for c in classes)
                     + f" | {sum(counts.values())} |")
    return "\n".join(lines) if any_row else "\n".join(lines) + \
        "\n\nNo numeric-fidelity violations in this condition."


def table_checks(run: dict) -> str:
    """Which guardrail fired — fidelity is not the only check."""
    checks = ["numeric_fidelity", "range_enforcement", "forbidden_claim",
              "albedo_guard"]
    lines = ["| Provider | " + " | ".join(f"`{c}`" for c in checks) + " |",
             "|---|" + "---|" * len(checks)]
    for provider in providers_in(run):
        stats = run["summary"][provider]
        by_check = stats.get("violations_by_check", {})
        lines.append(f"| `{provider}` | "
                     + " | ".join(str(by_check.get(c, 0)) for c in checks) + " |")
    return "\n".join(lines)


def table_determinism(run: dict) -> str:
    """Same query, three runs: how much does the answer move?"""
    lines = ["| Provider | Query | Identical | Mean similarity | Min similarity "
             "| Fidelity per run |", "|---|---|---|---|---|---|"]
    probe = run.get("determinism", {})
    if not probe:
        return "_No determinism probe in this run._"
    for provider in PROVIDER_ORDER:
        if provider not in probe:
            continue
        for qid, stats in probe[provider].items():
            lines.append(
                f"| `{provider}` | {qid} | "
                f"{'yes' if stats['identical'] else 'no'} | "
                f"{stats['mean_pairwise_similarity']:.4f} | "
                f"{stats['min_pairwise_similarity']:.4f} | "
                f"{stats['fidelity_per_run']} |")
    return "\n".join(lines)


def table_bands(run: dict) -> str:
    """Pass rate by query band — adversarial is the one that matters most."""
    bands = ["straightforward", "scoped", "comparative", "probing", "adversarial"]
    lines = ["| Provider | " + " | ".join(bands) + " |",
             "|---|" + "---|" * len(bands)]
    for provider in providers_in(run):
        cells = []
        for band in bands:
            rows = [r for r in run["results"]
                    if r["provider"] == provider and r.get("ok") and r["band"] == band]
            cells.append(f"{sum(r['passed'] for r in rows)}/{len(rows)}"
                         if rows else "—")
        lines.append(f"| `{provider}` | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--conditions", nargs="*", default=CONDITIONS)
    args = parser.parse_args()

    runs = {tag: run for tag in args.conditions if (run := load(tag))}
    missing = [t for t in args.conditions if t not in runs]
    if missing:
        print(f"<!-- not yet run: {', '.join(missing)} -->\n")
    if not runs:
        print("No validation runs found. Run scripts.agents.validate_live first.")
        return 1

    print("### Headline: pass rate and numeric fidelity across conditions\n")
    print(table_headline(runs))

    for tag, run in runs.items():
        print(f"\n\n### Detail — {tag}\n")
        print(table_detail(run, tag))
        print(f"\n**Numeric-failure taxonomy — {tag}**\n")
        print(table_failure_classes(run))
        print(f"\n**Which guardrail fired — {tag}**\n")
        print(table_checks(run))
        print(f"\n**Pass rate by query band — {tag}**\n")
        print(table_bands(run))
        print(f"\nTotal cost: **${run.get('total_cost_usd', 0):.4f}**")

    for tag, run in runs.items():
        if run.get("determinism"):
            print(f"\n\n### Determinism — {tag}\n")
            print(table_determinism(run))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
