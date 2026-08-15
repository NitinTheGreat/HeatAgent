"""Catalogue of cooling interventions, and the guard that keeps albedo out of it.

Data-driven on purpose: adding an intervention means appending a `Intervention`
to `CATALOGUE`, not editing any logic. Screening (`applicability.py`) and
selection (`optimize.py`) both read this list and nothing else.

**Costs.** Four of the five carry a published figure with the source named in the
entry. The fifth — a built pocket park in NYC — has no figure I could source at
the specification implied here, so it is marked `cost_is_assumed = True` and its
number is a stated assumption rather than a precise-looking invention. The report
repeats that flag.

**Cooling effect is deliberately not implemented.** `expected_cooling()` returns
None for every entry. This phase decides *what* and *where*; Phase 6 decides *how
much cooler*, and it does that by supplying one function to `optimize.py` — not
by editing this catalogue or the optimiser.

**Constraint 2 (albedo).** The Phase 2 investigation found `albedo_*` encodes
building shadow geometry, not surface reflectivity, and Phase 3's SHAP confirmed
it. Deciding a cool-roof intervention from an albedo feature would be deciding it
from how tall the neighbours are. `FORBIDDEN_FEATURES` and
`assert_no_forbidden_features()` exist to make that impossible to do by accident;
every module that reads cell features calls the guard.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

# ---------------------------------------------------------------------------
# Constraint 2 guard
# ---------------------------------------------------------------------------
FORBIDDEN_FEATURE_PREFIXES = ("albedo",)

FORBIDDEN_REASON = (
    "albedo_* columns encode building-shadow geometry rather than surface "
    "reflectivity (Phase 2 finding, confirmed by Phase 3 SHAP). Using them to "
    "decide a cool-roof or cool-pavement intervention would be deciding it from "
    "how tall the surrounding buildings are. Use land cover instead: "
    "ndvi_mean_100m, ndbi_mean_100m, building_area_frac_200m."
)


class ForbiddenFeatureError(RuntimeError):
    """Raised when recommendation logic touches a shadow-confounded feature."""


def is_forbidden(name: str) -> bool:
    return name.lower().startswith(FORBIDDEN_FEATURE_PREFIXES)


def assert_no_forbidden_features(names, context: str) -> None:
    """Hard stop if any shadow-confounded feature reaches recommendation logic."""
    offenders = sorted({n for n in names if is_forbidden(n)})
    if offenders:
        raise ForbiddenFeatureError(
            f"{context} referenced shadow-confounded feature(s): "
            f"{', '.join(offenders)}.\n{FORBIDDEN_REASON}"
        )


# ---------------------------------------------------------------------------
# Feature roles (Constraint 3)
# ---------------------------------------------------------------------------
# Features an intervention can actually move. Note that albedo is excluded even
# though docs/feature_importance.json marks it actionable — it is actionable in
# principle and unusable in practice, for the reason above.
ACTIONABLE_FEATURES = {
    "ndvi_point", "ndvi_mean_100m", "ndvi_std_100m",
    "ndbi_point", "ndbi_mean_100m", "ndbi_std_100m",
    "building_area_frac_200m",
}

# Features that explain why a cell is hot but that a city cannot change.
DIAGNOSTIC_FEATURES = {
    "elevation_m", "dist_to_water_m", "dist_to_major_road_m", "dist_to_park_m",
    "building_height_mean_200m", "building_height_max_200m", "building_height_n_200m",
    "building_count_200m",
    "lst_point_c", "lst_mean_100m_c", "lst_std_100m_c",
    "ndwi_point", "ndwi_mean_100m", "ndwi_std_100m",
}


def feature_role(name: str) -> str:
    if is_forbidden(name):
        return "excluded"          # shadow-confounded, never used to decide anything
    if name in ACTIONABLE_FEATURES:
        return "actionable"
    return "diagnostic"


# ---------------------------------------------------------------------------
# Catalogue
# ---------------------------------------------------------------------------
CELL_AREA_M2 = 10_000.0   # a 100 m prediction grid cell


@dataclass(frozen=True)
class Intervention:
    id: str
    name: str
    description: str

    # Which model feature(s) this lever moves. Phase 6 reads these to translate
    # a deployment quantity into a predicted temperature change.
    modifies: tuple[str, ...]

    unit: str                    # human-readable deployment unit
    unit_area_m2: float | None   # m2 of treated surface per unit, None for count units
    cost_per_unit_usd: float
    cost_source: str
    cost_is_assumed: bool = False

    # Preconditions, evaluated against a cell's feature dict by applicability.py.
    # Each entry is (feature, comparator, threshold, plain-language reason).
    preconditions: tuple[tuple[str, str, float, str], ...] = field(default_factory=tuple)

    # Max deployable units in one cell, from that cell's features.
    capacity: Callable[[dict], float] | None = None

    def expected_cooling(self, units: float, cell: dict) -> None:
        """Deliberately unimplemented — Phase 6 supplies this.

        Returning None rather than a guessed number keeps the placeholder
        impossible to mistake for a result. `optimize.py` takes its cooling
        estimates from an injected function, so Phase 6 replaces one function
        and the optimiser is untouched.
        """
        return None


# --- capacity helpers -------------------------------------------------------
def _open_fraction(cell: dict) -> float:
    """Share of the cell not under a building, clamped to [0, 1]."""
    return max(0.0, min(1.0, 1.0 - float(cell.get("building_area_frac_200m", 0.0))))


def _roof_area_m2(cell: dict) -> float:
    """Roof area in the cell.

    Approximated from `building_area_frac_200m`, which is measured over a 200 m
    buffer and applied to a 100 m cell. That mismatch smooths the estimate over
    the neighbourhood rather than the block; it is the only footprint fraction
    Phase 2 produced, and the approximation is recorded in the report.
    """
    return float(cell.get("building_area_frac_200m", 0.0)) * CELL_AREA_M2


def _paved_area_m2(cell: dict) -> float:
    """Impervious surface that is not roof: streets, lots, hard ground.

    NDVI is the vegetation share; whatever is neither building nor vegetation is
    treated as pavement.
    """
    vegetated = max(0.0, min(1.0, float(cell.get("ndvi_mean_100m", 0.0))))
    non_building = _open_fraction(cell)
    return max(0.0, non_building - vegetated) * CELL_AREA_M2


def _street_tree_capacity(cell: dict) -> float:
    """Plantable street trees in a 100 m cell.

    NYC street trees sit roughly every 7-8 m along a kerb. A 100 m cell in the
    Manhattan/Bronx grid touches on the order of 200-400 m of kerb, so a fully
    plantable cell holds ~40 trees. Scaled by the open fraction, and reduced
    where vegetation is already dense (little room left, less to gain).
    """
    max_trees = 40.0
    room = _open_fraction(cell)
    already_green = max(0.0, min(1.0, float(cell.get("ndvi_mean_100m", 0.0))))
    return max(0.0, max_trees * room * (1.0 - already_green))


CATALOGUE: list[Intervention] = [
    Intervention(
        id="street_trees",
        name="Street tree planting",
        description=(
            "Plant street trees along kerbs and in sidewalk pits. Shades the "
            "pavement and cools the air by transpiring water."
        ),
        modifies=("ndvi_mean_100m",),
        unit="tree",
        unit_area_m2=None,
        # NYC Parks' own delivered cost, not a national average: contracts cover
        # sidewalk opening, topsoil, the tree, and two years of maintenance.
        # Crain's New York Business / Forest for All NYC, 2023: "It costs the
        # city $3,300 to plant a tree."
        cost_per_unit_usd=3_300.0,
        cost_source="Crain's New York Business / Forest for All NYC (2023), NYC Parks delivered cost per street tree",
        preconditions=(
            ("building_area_frac_200m", "<=", 0.75,
             "almost no open ground: the cell is {value:.0%} building footprint"),
            ("ndvi_mean_100m", "<=", 0.55,
             "already well vegetated (NDVI {value:.2f}) — little room or need for more canopy"),
        ),
        capacity=_street_tree_capacity,
    ),
    Intervention(
        id="cool_roof",
        name="Cool roof coating",
        description=(
            "Coat existing dark roofs with a high-reflectance white coating so "
            "they absorb less sunlight. Cheapest roof-side lever."
        ),
        # NOTE: gated on roof availability, never on an albedo feature.
        modifies=("building_area_frac_200m",),
        unit="1,000 m² of roof",
        unit_area_m2=1_000.0,
        # $0.50-$4.50/sq ft for coating an existing roof; midpoint $2.50/sq ft
        # -> $26.9/m2 -> ~$26,900 per 1,000 m2.
        cost_per_unit_usd=26_900.0,
        cost_source="HomeGuide / Angi (2026) roof-coating cost survey, $0.50-$4.50 per sq ft; midpoint $2.50 applied",
        preconditions=(
            ("building_area_frac_200m", ">=", 0.15,
             "too little roof area to be worth mobilising: {value:.0%} building footprint"),
            ("building_count_200m", ">=", 5,
             "only {value:.0f} buildings within 200 m — not enough roofs to batch"),
        ),
        capacity=lambda cell: _roof_area_m2(cell) / 1_000.0,
    ),
    Intervention(
        id="green_roof",
        name="Green roof",
        description=(
            "Convert roof area to a vegetated assembly. Cools by shading and "
            "evapotranspiration and holds stormwater, but needs structural "
            "capacity and costs far more than a coating."
        ),
        modifies=("ndvi_mean_100m", "building_area_frac_200m"),
        unit="1,000 m² of roof",
        unit_area_m2=1_000.0,
        # $10-$35/sq ft installed; EPA puts extensive systems at $10+/sq ft and
        # intensive at $25+. Midpoint $20/sq ft -> ~$215,000 per 1,000 m2.
        cost_per_unit_usd=215_000.0,
        cost_source="HomeGuide (2026) $10-$35 per sq ft, consistent with US EPA extensive/intensive green-roof ranges; midpoint $20 applied",
        preconditions=(
            ("building_area_frac_200m", ">=", 0.20,
             "too little roof area for a green-roof programme: {value:.0%} building footprint"),
            ("building_count_200m", ">=", 5,
             "only {value:.0f} buildings within 200 m"),
            # Taller stock is generally newer/steel-framed and more likely to
            # carry a saturated green-roof load. A crude structural proxy, and
            # flagged as such in the report.
            ("building_height_mean_200m", ">=", 8.0,
             "mean roof height {value:.1f} m suggests low-rise stock unlikely to "
             "carry a saturated green-roof load without retrofit"),
        ),
        capacity=lambda cell: _roof_area_m2(cell) / 1_000.0,
    ),
    Intervention(
        id="cool_pavement",
        name="Reflective pavement coating",
        description=(
            "Apply a light-coloured sealant to asphalt so the road surface "
            "reflects more sunlight and stores less heat."
        ),
        modifies=("ndbi_mean_100m",),
        unit="1,000 m² of pavement",
        unit_area_m2=1_000.0,
        # CoolSeal-type products: $0.60-$0.80/sq ft applied -> ~$7.50/m2.
        cost_per_unit_usd=7_500.0,
        cost_source="Cool-pavement pilot reporting (Phoenix / LA CoolSeal, Cronkite News & ASCE 2021), $0.60-$0.80 per sq ft applied",
        preconditions=(
            ("ndbi_mean_100m", ">=", -0.10,
             "surface is not predominantly impervious (NDBI {value:.2f})"),
            ("ndvi_mean_100m", "<=", 0.45,
             "mostly vegetated (NDVI {value:.2f}) — little pavement to treat"),
            ("building_area_frac_200m", "<=", 0.80,
             "almost entirely built over: {value:.0%} building footprint"),
        ),
        capacity=lambda cell: _paved_area_m2(cell) / 1_000.0,
    ),
    Intervention(
        id="pocket_park",
        name="Pocket park / vegetated lot conversion",
        description=(
            "Convert a vacant or hard-surfaced lot into planted open space. The "
            "largest per-square-metre cooling lever available, and the most "
            "expensive and slowest to deliver."
        ),
        modifies=("ndvi_mean_100m", "ndbi_mean_100m"),
        unit="1,000 m² of converted lot",
        unit_area_m2=1_000.0,
        # ASSUMED. Sourced figures exist for bare-minimum greening — Philadelphia
        # LandCare runs about $1.00/sq ft for initial clearing and seeding, and
        # older PAS guidance put vest-pocket parks near $3.50/sq ft including
        # land — but neither describes a built NYC park with drainage, paths,
        # planting and land cost. $250,000 per 1,000 m2 (~$23/sq ft) is a stated
        # assumption for that specification, not a sourced figure.
        cost_per_unit_usd=250_000.0,
        cost_source="ASSUMED. Lower bound sourced: Philadelphia LandCare ~$1.00/sq ft initial greening (Shelterforce 2018); no sourced figure found for a built NYC pocket park including land",
        cost_is_assumed=True,
        preconditions=(
            ("building_area_frac_200m", "<=", 0.45,
             "no available open land: {value:.0%} of the area is building footprint"),
            ("ndvi_mean_100m", "<=", 0.35,
             "already green (NDVI {value:.2f}) — conversion would add little"),
        ),
        # Only a slice of the open ground in a cell is ever convertible; most is
        # active roadway or private yard. 15% is a deliberately conservative cap.
        capacity=lambda cell: _open_fraction(cell) * CELL_AREA_M2 * 0.15 / 1_000.0,
    ),
]

BY_ID = {item.id: item for item in CATALOGUE}


def all_referenced_features() -> set[str]:
    """Every feature the catalogue reads, for the Constraint 2 guard."""
    names: set[str] = set()
    for item in CATALOGUE:
        names.update(item.modifies)
        names.update(p[0] for p in item.preconditions)
    return names


# Fail at import time if the catalogue itself ever references albedo.
assert_no_forbidden_features(all_referenced_features(), "interventions.CATALOGUE")
