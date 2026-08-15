"""Literature-derived cooling coefficients, with sources, contexts and caveats.

**These are estimates transferred from published studies in other cities. They are
not measurements from this dataset.** No intervention in this study has been
deployed, and none has been validated here. Every entry therefore carries a low
and a high bound as well as a central value, and nothing downstream is permitted
to collapse to a point estimate.

Three things are recorded for every coefficient because they decide whether it
transfers to this project at all:

* **quantity** — air temperature, surface temperature, or indoor. Our ground
  truth is near-surface air temperature from a vehicle traverse. Surface-temperature
  coefficients are not interchangeable with it and are flagged.
* **time of day** — our readings are 15:00-16:00 local. Afternoon-measured values
  transfer best; daily-average and night values do not.
* **climate** — NYC is humid continental (Köppen Dfa). Studies from arid
  Phoenix or tropical cities carry a transferability warning.

**One anchor supplied in the brief did not check out.** It cited Santamouris
(Solar Energy 103, 2014) for a peak ambient reduction of 0.57-2.3 K per 0.1
albedo. That paper reports **0.3 K for average** ambient temperature and **0.9 K
for peak**, per 0.1 albedo increase. The 0.57-2.3 K figure could not be located
in that source, so it is not used. See `UNVERIFIED_ANCHORS` below.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Coefficient:
    """One literature-derived cooling relationship."""

    id: str
    label: str

    # Effect size. `per_unit` names what one unit of `driver` means.
    central: float
    low: float
    high: float
    units: str          # e.g. "degC per +0.1 canopy fraction"
    driver: str         # the physical quantity that changes

    quantity: str       # "air temperature" | "surface temperature" | "indoor"
    time_of_day: str
    climate: str
    scale: str          # spatial scale the effect was measured at

    sources: tuple[str, ...]
    caveats: tuple[str, ...] = field(default_factory=tuple)
    is_assumed: bool = False

    def bounds(self) -> tuple[float, float, float]:
        return self.low, self.central, self.high

    @property
    def spread_ratio(self) -> float:
        """High/low. A large value means the literature does not agree."""
        return self.high / self.low if self.low > 0 else float("inf")


# ---------------------------------------------------------------------------
# a) Tree canopy
# ---------------------------------------------------------------------------
TREE_CANOPY = Coefficient(
    id="tree_canopy",
    label="Air-temperature cooling per +10% tree canopy cover",
    # The three sources below disagree by more than a factor of ten. The central
    # value is the global meta-analysis; the bounds are the two extremes rather
    # than a comfortable interval around the middle.
    central=0.30,
    low=0.07,
    high=0.80,
    units="degC per +0.10 canopy fraction",
    driver="canopy fraction",
    quantity="air temperature",
    time_of_day="afternoon (Boston study) / daily summer (meta-analyses)",
    climate="mixed; Boston value is humid continental like NYC",
    scale="neighbourhood, 10-100 m",
    sources=(
        "Smith, I.A., Li, D., Fork, D.K., Wellenius, G.A., Hutyra, L.R. (2025). "
        "Integrated tree canopy expansion and cool roofs can optimize air temperature "
        "and heat exposure reductions in Boston. Communications Earth & Environment. "
        "DOI 10.1038/s43247-025-02462-3. Afternoon marginal effect: -0.07 degC per +0.1 "
        "canopy fraction. LOW BOUND.",
        "World Resources Institute, Cooling Potential of Urban Trees (global "
        "meta-analysis): approximately -0.3 degC per +10% canopy. "
        "https://www.wri.org/insights/urban-trees-cooling-potential. CENTRAL.",
        "Increasing tree canopy lowers urban air temperature by up to 1.5 degC in "
        "heat-prone areas (2025). npj Urban Sustainability. "
        "DOI 10.1038/s42949-025-00277-x. -0.8 degC per +10% canopy, -1.5 degC per "
        "+30%, in heat-prone areas. HIGH BOUND.",
    ),
    caveats=(
        "The literature spans a factor of 11 (0.07 to 0.80 degC per 10% canopy). This "
        "is the widest disagreement of any coefficient here and it dominates the "
        "uncertainty in any tree-planting estimate.",
        "The Boston value is the most transferable on every axis that matters - "
        "northeastern US, afternoon, air temperature, statistical downscaling over a "
        "real city - and it is also the smallest by an order of magnitude. Choosing "
        "the central value over it is a deliberate, and arguably generous, choice.",
        "The npj high bound applies specifically to heat-prone areas, which is what a "
        "hotspot is, so it is not obviously inapplicable here.",
        "Newly planted street trees deliver a fraction of mature-canopy cooling for "
        "the first 10-20 years. None of these coefficients model establishment time.",
    ),
)

# ---------------------------------------------------------------------------
# b) Cool roof
# ---------------------------------------------------------------------------
COOL_ROOF = Coefficient(
    id="cool_roof",
    label="Air-temperature cooling per +0.1 roof albedo",
    central=0.61,
    low=0.30,
    high=0.90,
    units="degC per +0.10 albedo",
    driver="albedo",
    quantity="air temperature",
    time_of_day="afternoon (central); summer average (low); summer peak (high)",
    climate="Boston humid continental (central) - closely matches NYC",
    scale="neighbourhood to city",
    sources=(
        "Smith et al. (2025), Communications Earth & Environment, "
        "DOI 10.1038/s43247-025-02462-3. Afternoon marginal effect -0.61 degC per "
        "+0.1 albedo, southern New England, 2021-2022. CENTRAL - the best-matched "
        "source in this library for climate, season, hour and measured quantity.",
        "Santamouris, M. (2014). Cooling the cities - A review of reflective and green "
        "roof mitigation technologies to fight heat island and improve comfort in "
        "urban environments. Solar Energy 103, 682-703. "
        "DOI 10.1016/j.solener.2012.07.003. Reports -0.3 K average ambient and -0.9 K "
        "peak ambient per +0.1 city-wide albedo. LOW and HIGH bounds respectively.",
        "US EPA, Using Cool Roofs to Reduce Heat Islands. Cited for context only - its "
        "headline figures concern roof-surface and indoor temperature, which are NOT "
        "interchangeable with ambient air temperature and are deliberately excluded.",
    ),
    caveats=(
        "Indoor and roof-surface effects are much larger than ambient air effects and "
        "are frequently conflated in advocacy material. Only ambient air-temperature "
        "values are used here.",
        "Santamouris' figures are for a city-wide albedo change; applying them to a "
        "single 100 m cell attributes a mesoscale effect to a local deployment and "
        "probably overstates the local result.",
        "Marginal regression coefficients are being extrapolated to large albedo "
        "changes. A dark roof coated white gains roughly +0.4 to +0.5 albedo, which is "
        "four to five times the range these coefficients were fitted over.",
    ),
)

# ---------------------------------------------------------------------------
# c) Green roof
# ---------------------------------------------------------------------------
GREEN_ROOF = Coefficient(
    id="green_roof",
    label="Street-level air-temperature cooling per +0.1 roof-area fraction greened",
    # Deliberately small. Green roofs do a great deal for roof surface temperature,
    # stormwater and building energy, and very little for the air at street level.
    central=0.10,
    low=0.00,
    high=0.35,
    units="degC per +0.10 of roof area converted",
    driver="green roof fraction",
    quantity="air temperature at pedestrian level",
    time_of_day="daytime",
    climate="mixed; London modelling study is maritime temperate",
    scale="pedestrian level, street canyon",
    sources=(
        "Brousse, O. et al. (2024). Cool Roofs Could Be Most Effective at Reducing "
        "Outdoor Urban Temperatures in London Compared With Other Roof Top and "
        "Vegetation Interventions. Geophysical Research Letters. "
        "DOI 10.1029/2024GL109634. Finds cool roofs about -1.2 degC city-wide while "
        "green roofs are approximately 0 degC. LOW BOUND.",
        "Global investigation of pedestrian-level cooling and energy-saving potentials "
        "of green and cool roofs in 43 megacities (2025), Building and Environment. "
        "Reports pedestrian-level reductions of about 0.05 degC (Paris) and 0.1 degC "
        "(Tokyo). CENTRAL.",
        "Reported maxima for intensive green roofs reach about 0.35 degC at pedestrian "
        "level. HIGH BOUND.",
    ),
    caveats=(
        "THE SOURCES DISAGREE ON SIGN OF ADVANTAGE. The London modelling study finds "
        "green roofs give essentially no street-level cooling and are outperformed by "
        "cool roofs; the 43-megacity study finds green roofs beat cool roofs at "
        "pedestrian level. Both are retained, and the disagreement is why the low "
        "bound is zero.",
        "A green roof's benefits are largely NOT street-level air temperature: roof "
        "surface temperature, building energy use and stormwater retention are much "
        "larger effects. Crediting this intervention only with its street-level "
        "cooling understates its value while being the correct thing to do for this "
        "model, whose target is street-level air temperature.",
        "At roughly 8x the cost of a cool roof per square metre for a fraction of the "
        "street-level cooling, this intervention will rarely be selected on cooling "
        "grounds alone. That is a real conclusion, not an artefact.",
    ),
)

# ---------------------------------------------------------------------------
# d) Reflective pavement
# ---------------------------------------------------------------------------
REFLECTIVE_PAVEMENT = Coefficient(
    id="cool_pavement",
    label="Air-temperature cooling per +0.1 pavement albedo",
    # Derived: the Pacoima deployment raised albedo by roughly 0.15-0.25 and
    # measured -0.2 degC afternoon air temperature directly, implying about
    # -0.08 to -0.13 degC per +0.1 albedo. The difference-of-difference estimate
    # in the same study reached -1.2 degC, implying up to about -0.5.
    central=0.15,
    low=0.08,
    high=0.50,
    units="degC per +0.10 albedo",
    driver="albedo",
    quantity="air temperature",
    time_of_day="afternoon",
    climate="Pacoima and Phoenix are hot-arid; NYC is humid continental. "
            "Transferability is WEAKER than for the roof coefficients.",
    scale="neighbourhood, street level",
    sources=(
        "Micrometeorological effects and thermal-environmental benefits of cool "
        "pavements: findings from a detailed observational field study in Pacoima, "
        "California (2024). Environmental Research Communications. "
        "DOI 10.1088/2515-7620/ad2a8e. Afternoon air temperature -0.2 degC by direct "
        "comparison and -1.2 degC by difference-of-difference; surface temperature "
        "10-13 degC lower; mean radiant temperature 5-7 degC HIGHER at midday.",
        "Solar reflective pavements - A policy panacea to heat mitigation? (2020). "
        "Environmental Research Letters. DOI 10.1088/1748-9326/ab87d4. The standing "
        "critique of pedestrian radiant load.",
    ),
    caveats=(
        "REPORT THIS ALONGSIDE ANY PAVEMENT RECOMMENDATION: reflective pavement lowers "
        "air temperature while RAISING mean radiant temperature on the treated surface "
        "by 5-7 degC at midday, because it reflects shortwave radiation onto people "
        "standing on it. A pedestrian in the middle of a treated street can be less "
        "comfortable even though the air is cooler. The same study found no MRT "
        "penalty for people on the sidewalk rather than the roadway.",
        "This model's target is air temperature, so the optimiser sees only the "
        "benefit and none of the radiant penalty. Any deployment decision must weigh "
        "the MRT effect separately - the model cannot.",
        "The source deployments are in hot-arid climates. Humid continental "
        "transferability is untested.",
    ),
)

# ---------------------------------------------------------------------------
# e) Pocket park / vegetated conversion
# ---------------------------------------------------------------------------
POCKET_PARK = Coefficient(
    id="pocket_park",
    label="Local air-temperature cooling from converting 1,000 m2 to vegetated open space",
    # The park cooling island literature is dominated by parks far larger than a
    # pocket park, and mostly measures LST rather than air temperature. Both
    # facts push the usable value well below the headline PCI numbers.
    central=0.30,
    low=0.00,
    high=1.00,
    units="degC within the treated cell per 1,000 m2 converted",
    driver="vegetated open space",
    quantity="air temperature (inferred; much of the source literature is surface temperature)",
    time_of_day="daytime",
    climate="mixed, including tropical sources",
    scale="park interior and 50-240 m beyond its edge",
    sources=(
        "Park cooling island reviews report PCI of 0.75-6.84 degC with a mean near "
        "2.87 degC, but predominantly from land surface temperature and for parks "
        "orders of magnitude larger than a pocket park.",
        "A study of size threshold for cooling effect in urban parks (2024), reporting "
        "that parks larger than 2 hectares deliver about 1 degC of cooling relative to "
        "surroundings, detectable to roughly 50 m.",
        "Reported cooling distances range from about 50 m to 240 m depending on park "
        "size and vegetation density.",
    ),
    caveats=(
        "SIZE THRESHOLD NOT MET. The documented cooling threshold is about 2 hectares. "
        "One deployment unit here is 1,000 m2 = 0.1 hectare, twenty times smaller. The "
        "headline PCI values do not transfer, and the high bound of 1.0 degC is set "
        "from the 2-hectare result rather than from the 2.87 degC mean.",
        "Most PCI figures are land surface temperature, which varies far more than air "
        "temperature. Using them directly would overstate air-temperature cooling.",
        "The low bound is zero because a lot at this scale may produce no detectable "
        "air-temperature signal at all.",
        "This is the least transferable coefficient in the library, and it sits on the "
        "intervention whose COST is also an assumption (Phase 5). Estimates for pocket "
        "parks are the weakest numbers this project produces.",
    ),
)

CATALOGUE: dict[str, Coefficient] = {
    c.id: c for c in (TREE_CANOPY, COOL_ROOF, GREEN_ROOF, REFLECTIVE_PAVEMENT, POCKET_PARK)
}

# Map the Phase 5 intervention ids onto these coefficients.
INTERVENTION_TO_COEFFICIENT = {
    "street_trees": "tree_canopy",
    "cool_roof": "cool_roof",
    "green_roof": "green_roof",
    "cool_pavement": "cool_pavement",
    "pocket_park": "pocket_park",
}

# ---------------------------------------------------------------------------
# Anchors from the brief that could not be verified
# ---------------------------------------------------------------------------
UNVERIFIED_ANCHORS = [
    {
        "claim": "Santamouris (Solar Energy 103, 2014): peak ambient reduction "
                 "0.57-2.3 K per 0.1 albedo increase",
        "finding": "NOT CONFIRMED. That paper reports -0.3 K for AVERAGE ambient "
                   "temperature and -0.9 K for PEAK ambient temperature per +0.1 "
                   "albedo. Repeated searches did not locate a 0.57-2.3 K range in "
                   "this source.",
        "action": "The verified 0.3 K and 0.9 K figures are used as the low and high "
                  "bounds for the cool-roof coefficient. The unverified range is not "
                  "used anywhere.",
    },
]


def summary_rows() -> list[dict]:
    """Flat rows for the report table."""
    return [
        {
            "id": c.id,
            "label": c.label,
            "low": c.low,
            "central": c.central,
            "high": c.high,
            "spread_ratio": round(c.spread_ratio, 1) if c.low > 0 else None,
            "units": c.units,
            "quantity": c.quantity,
            "time_of_day": c.time_of_day,
            "climate": c.climate,
            "is_assumed": c.is_assumed,
            "n_sources": len(c.sources),
            "n_caveats": len(c.caveats),
        }
        for c in CATALOGUE.values()
    ]
