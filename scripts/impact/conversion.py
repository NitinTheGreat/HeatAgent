"""Convert between UHI Index (dimensionless) and degrees Celsius.

The model predicts a dimensionless index with mean ~1.0 and standard deviation
0.0163. The literature reports cooling in degC. Something has to bridge them, and
that something is an approximation — so it is derived here from the data, with its
uncertainty measured and carried, rather than written in as a magic constant.

**Derivation.** Ordinary least squares of `lst_mean_100m_c` (satellite land
surface temperature, degC) on `UHI Index` across the modelled points. The slope
is degC of surface temperature per unit of index.

**The caveat that matters more than the number.** These are two different
physical quantities:

* the **UHI Index** comes from a ground traverse of near-surface **air**
  temperature, on 2021-07-24, 15:00-16:00;
* **LST** is **surface** temperature from a satellite overpass 33 days later.

Surface temperature swings far more than air temperature over the same ground —
a black roof can sit 20 degC above the air above it, while the air itself varies
by a few degrees across a city. So a slope fitted against LST **overstates** degC
of air temperature per index unit, and the bias has a known direction. Every degC
figure downstream is therefore an upper-ish estimate, and the conversion's own
confidence interval is propagated into the published ranges rather than dropped.

The honest reading: **index units are what this project actually models; the degC
figures are an interpretable gloss with a documented bias.** Both are reported
everywhere.

Usage
-----
    python -m scripts.impact.conversion
"""

from __future__ import annotations

import json
from dataclasses import dataclass

import numpy as np
import pandas as pd

from ..model import config as mcfg
from . import config as icfg


@dataclass(frozen=True)
class Conversion:
    """degC per one unit of UHI Index, with uncertainty."""

    slope: float
    slope_lo: float          # 95% CI lower
    slope_hi: float          # 95% CI upper
    intercept: float
    r2: float
    n: int
    stderr: float

    def index_to_degc(self, index_delta: float) -> tuple[float, float, float]:
        """(low, central, high) degC for a change in index units."""
        values = sorted(index_delta * s for s in (self.slope_lo, self.slope, self.slope_hi))
        return values[0], index_delta * self.slope, values[2]

    def degc_to_index(self, degc: float) -> tuple[float, float, float]:
        """(low, central, high) index units for a change in degC.

        Note the inversion: a *larger* slope means a given degC corresponds to a
        *smaller* index change, so the bounds swap over.
        """
        values = sorted(degc / s for s in (self.slope_lo, self.slope, self.slope_hi) if s != 0)
        return values[0], degc / self.slope, values[-1]

    def as_dict(self) -> dict:
        return {
            "degc_per_index_unit": self.slope,
            "ci95_low": self.slope_lo,
            "ci95_high": self.slope_hi,
            "intercept_degc": self.intercept,
            "r2": self.r2,
            "n": self.n,
            "stderr": self.stderr,
            "relative_ci_width": (self.slope_hi - self.slope_lo) / self.slope
            if self.slope else None,
            "caveat": (
                "Slope is degC of SURFACE temperature (satellite LST, +33 days) per "
                "unit of an AIR temperature index (ground traverse). Surface "
                "temperature varies more than air temperature, so this slope likely "
                "OVERSTATES degC of air temperature per index unit. Direction of bias "
                "is known; magnitude is not."
            ),
        }


def derive(frame: pd.DataFrame | None = None) -> Conversion:
    if frame is None:
        frame = pd.read_csv(mcfg.MODEL_DATA_CSV)

    mask = frame["lst_mean_100m_c"].notna() & frame[mcfg.TARGET].notna()
    x = frame.loc[mask, mcfg.TARGET].to_numpy(dtype="float64")
    y = frame.loc[mask, "lst_mean_100m_c"].to_numpy(dtype="float64")
    n = len(x)

    x_mean, y_mean = x.mean(), y.mean()
    sxx = float(np.sum((x - x_mean) ** 2))
    slope = float(np.sum((x - x_mean) * (y - y_mean)) / sxx)
    intercept = float(y_mean - slope * x_mean)

    residuals = y - (intercept + slope * x)
    dof = n - 2
    s2 = float(np.sum(residuals ** 2) / dof)
    stderr = float(np.sqrt(s2 / sxx))
    # 1.96 is fine at n > 10,000.
    lo, hi = slope - 1.96 * stderr, slope + 1.96 * stderr

    ss_tot = float(np.sum((y - y_mean) ** 2))
    r2 = 1.0 - float(np.sum(residuals ** 2)) / ss_tot

    return Conversion(slope=slope, slope_lo=lo, slope_hi=hi, intercept=intercept,
                      r2=r2, n=n, stderr=stderr)


def main() -> int:
    conversion = derive()
    print("UHI Index -> degC conversion, derived by OLS on the modelled points\n")
    print(f"  regression : lst_mean_100m_c ~ UHI Index")
    print(f"  n          : {conversion.n:,}")
    print(f"  slope      : {conversion.slope:.3f} degC per index unit")
    print(f"  95% CI     : {conversion.slope_lo:.3f} to {conversion.slope_hi:.3f} "
          f"(+/- {(conversion.slope_hi - conversion.slope) / conversion.slope * 100:.1f}%)")
    print(f"  intercept  : {conversion.intercept:.2f} degC")
    print(f"  R2         : {conversion.r2:.4f}")

    std = 0.016298
    lo, mid, hi = conversion.index_to_degc(std)
    print(f"\n  one target standard deviation ({std:.6f} index) "
          f"= {lo:.2f} to {hi:.2f} degC (central {mid:.2f})")
    lo, mid, hi = conversion.degc_to_index(1.0)
    print(f"  1.0 degC = {lo:.5f} to {hi:.5f} index units (central {mid:.5f})")

    print(f"\n  R2 of {conversion.r2:.3f} means the index explains only "
          f"{conversion.r2 * 100:.0f}% of LST variance.")
    print("  That is expected - they are different physical quantities measured 33 days")
    print("  apart - and it is exactly why this conversion is reported as an")
    print("  approximation with a known upward bias rather than an exchange rate.")

    icfg.CONVERSION_JSON.parent.mkdir(parents=True, exist_ok=True)
    icfg.CONVERSION_JSON.write_text(json.dumps(conversion.as_dict(), indent=2),
                                    encoding="utf-8")
    print(f"\nWrote {icfg.CONVERSION_JSON.relative_to(icfg.REPO_ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
