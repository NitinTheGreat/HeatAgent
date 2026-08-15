"""Turn deployment quantities into cooling estimates, with uncertainty attached.

This is the function Phase 5 was built around. `cooling_estimate` has the same
signature as `optimize.default_cooling_estimate`, so swapping it in leaves the
optimiser, the three strategies, the comparison and the exports untouched.

The chain for one (cell, intervention, quantity):

    units
      -> physical change in the cell   (trees -> canopy fraction; m2 of roof
         coated -> effective cell albedo change; and so on)
      -> degC of cooling               (literature coefficient, low/central/high)
      -> saturation                    (diminishing returns, ASSUMED form)
      -> index units                   (empirical conversion, with its own CI)
      -> ceiling cap                   (Phase 5's actionable share)

Three of those steps are assumptions rather than measurements, and each is
labelled where it happens. Nothing returns a bare number: every estimate is a
(low, central, high) triple, and the optimiser consumes only the central value
while the exports carry all three.

**These are not predicted outcomes.** They are literature-transferred estimates
used to rank where intervention is most cost-effective. Nothing here has been
deployed or validated in this study area.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import config as cfg
from .coefficients import CATALOGUE, INTERVENTION_TO_COEFFICIENT
from .conversion import Conversion, derive

# Derived once — the regression is over 10,489 fixed rows.
_CONVERSION: Conversion | None = None


def conversion() -> Conversion:
    global _CONVERSION
    if _CONVERSION is None:
        _CONVERSION = derive()
    return _CONVERSION


@dataclass(frozen=True)
class Estimate:
    """A cooling estimate in both units, always as a range."""

    low_degc: float
    central_degc: float
    high_degc: float
    low_index: float
    central_index: float
    high_index: float
    capped: bool
    driver_change: float
    driver_units: str

    def as_dict(self) -> dict:
        return {
            "cooling_degc_low": round(self.low_degc, 5),
            "cooling_degc_central": round(self.central_degc, 5),
            "cooling_degc_high": round(self.high_degc, 5),
            "cooling_index_low": round(self.low_index, 7),
            "cooling_index_central": round(self.central_index, 7),
            "cooling_index_high": round(self.high_index, 7),
            "ceiling_capped": self.capped,
            "driver_change": round(self.driver_change, 5),
            "driver_units": self.driver_units,
        }


# ---------------------------------------------------------------------------
# Step 1 — deployment units to physical change
# ---------------------------------------------------------------------------
def physical_change(intervention_id: str, units: float, cell: dict) -> tuple[float, str]:
    """Translate deployment into the quantity the coefficient is defined over.

    Returned in the coefficient's own driver units: canopy fraction, albedo, or
    greened fraction of the cell. Pocket parks are the exception — their
    coefficient is already per 1,000 m2.
    """
    area = cfg.CELL_AREA_M2

    if intervention_id == "street_trees":
        # ASSUMPTION: 30 m2 of mature crown projection per NYC street tree.
        return (units * cfg.TREE_CANOPY_AREA_M2) / area, "canopy fraction of cell"

    if intervention_id == "cool_roof":
        # Coating raises albedo over the treated area only; the cell-average
        # albedo change is that gain diluted by the treated share of the cell.
        treated = units * 1_000.0
        return (treated / area) * cfg.COOL_ROOF_ALBEDO_GAIN, "cell-average albedo"

    if intervention_id == "cool_pavement":
        treated = units * 1_000.0
        return (treated / area) * cfg.COOL_PAVEMENT_ALBEDO_GAIN, "cell-average albedo"

    if intervention_id == "green_roof":
        treated = units * 1_000.0
        return treated / area, "greened fraction of cell"

    if intervention_id == "pocket_park":
        return units, "1,000 m2 converted"

    raise KeyError(f"no physical translation for {intervention_id}")


# ---------------------------------------------------------------------------
# Step 3 — diminishing returns
# ---------------------------------------------------------------------------
def saturate(raw: float, units: float, capacity: float) -> float:
    """Apply a saturating response in the fraction of cell capacity deployed.

    ASSUMED FUNCTIONAL FORM, not a measured relationship. Cooling cannot scale
    linearly with deployment — canopy closes, treatable area runs out, and the
    marginal tree shades ground the previous one already shaded. Modelled as

        factor = (1 - exp(-k * f)) / (1 - exp(-k)),   f = units / capacity

    which is 0 at f=0, 1 at f=1, and concave between. k = 2 is a moderate
    curvature; k -> 0 would be linear. The choice of k is a judgement, and §5 of
    the report tests how much it matters.
    """
    if capacity <= 0 or units <= 0:
        return 0.0
    fraction = min(1.0, units / capacity)
    k = cfg.SATURATION_K
    factor = (1.0 - np.exp(-k * fraction)) / (1.0 - np.exp(-k))
    # `raw` is the linear-extrapolation effect at full capacity scaled by
    # fraction; rescale so the saturating curve reaches the same value at f = 1.
    linear = raw / fraction if fraction > 0 else 0.0
    return float(linear * factor)


# ---------------------------------------------------------------------------
# Step 5 — actionable ceiling
# ---------------------------------------------------------------------------
def ceiling_index(cell: dict) -> float:
    """Most cooling any set of interventions can plausibly deliver in this cell.

    Phase 5 found only ~18.2% of a hotspot's SHAP attribution sits in features a
    city can change. A cell sitting `excess` above the study mean therefore has
    at most `ACTIONABLE_SHARE * excess` reachable, whatever is deployed.
    """
    predicted = float(cell.get("predicted_uhi_index", cfg.STUDY_MEAN_INDEX))
    excess = max(0.0, predicted - cfg.STUDY_MEAN_INDEX)
    return cfg.ACTIONABLE_SHARE * excess


# ---------------------------------------------------------------------------
# The estimator
# ---------------------------------------------------------------------------
CAP_EVENTS = {"calls": 0, "capped": 0}


def estimate(intervention_id: str, units: float, cell: dict,
             coefficient_mode: str = "central",
             coefficient_override: dict | None = None) -> Estimate:
    """Full (low, central, high) cooling estimate in degC and index units.

    `coefficient_mode` selects which end of the literature range to treat as the
    central value, for the sensitivity analysis: "central", "low", or "high".
    """
    if units <= 0:
        return Estimate(0, 0, 0, 0, 0, 0, False, 0.0, "")

    coefficient = CATALOGUE[INTERVENTION_TO_COEFFICIENT[intervention_id]]
    lo_c, mid_c, hi_c = coefficient.bounds()
    if coefficient_override and coefficient.id in coefficient_override:
        lo_c, mid_c, hi_c = coefficient_override[coefficient.id]
    if coefficient_mode == "low":
        mid_c = lo_c
    elif coefficient_mode == "high":
        mid_c = hi_c

    change, driver_units = physical_change(intervention_id, units, cell)

    # Coefficients are per 0.1 of their driver, except pocket parks (per unit).
    per_unit = change if intervention_id == "pocket_park" else change / 0.10

    capacity = float(cell.get("_capacity", 0.0)) or units
    degc = {
        key: saturate(value * per_unit, units, capacity)
        for key, value in (("low", lo_c), ("central", mid_c), ("high", hi_c))
    }

    # degC -> index. The conversion's CI widens the band; bounds are combined
    # CONSERVATIVELY (see config.UNCERTAINTY_COMBINATION): the low estimate uses
    # the coefficient low with the conversion that makes it smallest, and the
    # high estimate the reverse. These two uncertainties are not independent —
    # both come from the same absence of local measurement — so a conservative
    # combination is the defensible one.
    conv = conversion()
    index = {}
    for key, value in degc.items():
        lo_i, mid_i, hi_i = conv.degc_to_index(value)
        index[key] = {"low": lo_i, "central": mid_i, "high": hi_i}

    low_index = index["low"]["low"]
    central_index = index["central"]["central"]
    high_index = index["high"]["high"]

    # Ceiling.
    capped = False
    if cfg.ENFORCE_CEILING:
        cap = ceiling_index(cell)
        CAP_EVENTS["calls"] += 1
        if cap > 0 and central_index > cap:
            capped = True
            CAP_EVENTS["capped"] += 1
            scale = cap / central_index
            low_index *= scale
            central_index = cap
            high_index = min(high_index, cap)
            for key in degc:
                degc[key] *= scale

    return Estimate(
        low_degc=degc["low"], central_degc=degc["central"], high_degc=degc["high"],
        low_index=low_index, central_index=central_index, high_index=high_index,
        capped=capped, driver_change=change, driver_units=driver_units,
    )


def cooling_estimate(intervention_id: str, units: float, cell: dict) -> float:
    """Drop-in replacement for `optimize.default_cooling_estimate`.

    Same signature, returns the central estimate in index units — the same unit
    the provisional placeholder returned, so the optimiser needs no change.
    """
    return estimate(intervention_id, units, cell).central_index


def make_cooling_estimate(mode: str = "central", overrides: dict | None = None):
    """Build a cooling function for a given sensitivity scenario."""
    def fn(intervention_id: str, units: float, cell: dict) -> float:
        return estimate(intervention_id, units, cell,
                        coefficient_mode=mode,
                        coefficient_override=overrides).central_index
    return fn


def reset_cap_counter() -> None:
    CAP_EVENTS["calls"] = 0
    CAP_EVENTS["capped"] = 0


def cap_rate() -> float:
    return (CAP_EVENTS["capped"] / CAP_EVENTS["calls"] * 100.0
            if CAP_EVENTS["calls"] else 0.0)
