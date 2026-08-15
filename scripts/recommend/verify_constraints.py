"""Runnable proof that the three Phase 5 constraints are actually enforced.

The report claims albedo cannot reach a recommendation, that ranking is by
percentile, and that cooling values are unimplemented placeholders. A comment
asserting those things is not evidence. This runs them.

    python -m scripts.recommend.verify_constraints

Exit code 0 means every constraint held.
"""

from __future__ import annotations

import sys

from . import config as cfg
from .interventions import (
    CATALOGUE,
    ForbiddenFeatureError,
    all_referenced_features,
    assert_no_forbidden_features,
    feature_role,
    is_forbidden,
)


def main() -> int:
    checks: list[tuple[str, bool, str]] = []

    def check(name: str, passed: bool, detail: str = "") -> None:
        checks.append((name, bool(passed), detail))

    # --- Constraint 1: percentile ranking, no absolute threshold ------------
    check("hotspot cut is a percentile",
          isinstance(cfg.HOTSPOT_PERCENTILE, (int, float)) and 0 < cfg.HOTSPOT_PERCENTILE < 100,
          f"HOTSPOT_PERCENTILE = {cfg.HOTSPOT_PERCENTILE}")
    check("no absolute predicted-index threshold in config",
          not any(k for k in dir(cfg)
                  if "THRESHOLD" in k.upper() and "PERCENTILE" not in k.upper()),
          "config exposes no fixed index cut")

    # --- Constraint 2: albedo can never reach a decision --------------------
    try:
        assert_no_forbidden_features(["ndvi_mean_100m", "albedo_mean_100m"], "verify")
        check("guard blocks an albedo feature", False, "did NOT raise")
    except ForbiddenFeatureError:
        check("guard blocks an albedo feature", True, "raised as expected")

    try:
        from . import applicability
        applicability._read({"albedo_mean_100m": 0.17}, "albedo_mean_100m")
        check("applicability._read blocks albedo", False, "did NOT raise")
    except ForbiddenFeatureError:
        check("applicability._read blocks albedo", True, "raised as expected")
    except Exception as exc:
        check("applicability._read blocks albedo", False, f"{type(exc).__name__}")

    referenced = all_referenced_features()
    offenders = sorted(f for f in referenced if is_forbidden(f))
    check("shipped catalogue references no albedo feature", not offenders,
          f"{len(referenced)} features referenced, offenders={offenders}")

    check("albedo is classified 'excluded', not 'actionable'",
          feature_role("albedo_mean_100m") == "excluded",
          f"role = {feature_role('albedo_mean_100m')}")

    try:
        assert_no_forbidden_features(["ndvi_mean_100m", "building_area_frac_200m"], "verify")
        check("guard still allows legitimate features", True, "no false positive")
    except ForbiddenFeatureError:
        check("guard still allows legitimate features", False, "false positive")

    # --- Constraint 3 and the Phase 6 boundary ------------------------------
    unimplemented = all(item.expected_cooling(1.0, {}) is None for item in CATALOGUE)
    check("catalogue cooling effects are unimplemented placeholders", unimplemented,
          "every expected_cooling() returns None — Phase 6 supplies real values")

    roles = {feature_role(f) for item in CATALOGUE for f in item.modifies}
    check("every feature an intervention modifies is actionable",
          roles <= {"actionable"}, f"roles of modified features = {sorted(roles)}")

    # --- report -------------------------------------------------------------
    width = max(len(n) for n, _, _ in checks)
    print(f"{'check':<{width}s}  result  detail")
    print("-" * (width + 50))
    for name, passed, detail in checks:
        print(f"{name:<{width}s}  {'PASS' if passed else 'FAIL':<6s}  {detail}")

    failed = [n for n, p, _ in checks if not p]
    print()
    if failed:
        print(f"{len(failed)} CHECK(S) FAILED: {', '.join(failed)}")
        return 1
    print(f"All {len(checks)} constraint checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
