# Cooling coefficient library — sources and caveats

Literature-derived estimates transferred from published studies in other
cities. **Not measurements from this study area, and not predicted outcomes.**
Formatted for direct reuse in the paper.

| Intervention | Low | Central | High | Units | Quantity | Time of day |
|---|---|---|---|---|---|---|
| Air-temperature cooling per +10% tree canopy cover | 0.07 | **0.3** | 0.8 | degC per +0.10 canopy fraction | air temperature | afternoon (Boston study) / daily summer (meta-analyses) |
| Air-temperature cooling per +0.1 roof albedo | 0.3 | **0.61** | 0.9 | degC per +0.10 albedo | air temperature | afternoon (central); summer average (low); summer peak (high) |
| Street-level air-temperature cooling per +0.1 roof-area fraction greened | 0 | **0.1** | 0.35 | degC per +0.10 of roof area converted | air temperature at pedestrian level | daytime |
| Air-temperature cooling per +0.1 pavement albedo | 0.08 | **0.15** | 0.5 | degC per +0.10 albedo | air temperature | afternoon |
| Local air-temperature cooling from converting 1,000 m2 to vegetated open space | 0 | **0.3** | 1 | degC within the treated cell per 1,000 m2 converted | air temperature (inferred; much of the source literature is surface temperature) | daytime |

## Air-temperature cooling per +10% tree canopy cover

**Range:** 0.07 / **0.3** / 0.8 degC per +0.10 canopy fraction  ·  high/low spread ×11

- **Measured quantity:** air temperature
- **Time of day:** afternoon (Boston study) / daily summer (meta-analyses)
- **Climate context:** mixed; Boston value is humid continental like NYC
- **Spatial scale:** neighbourhood, 10-100 m

**Sources**

1. Smith, I.A., Li, D., Fork, D.K., Wellenius, G.A., Hutyra, L.R. (2025). Integrated tree canopy expansion and cool roofs can optimize air temperature and heat exposure reductions in Boston. Communications Earth & Environment. DOI 10.1038/s43247-025-02462-3. Afternoon marginal effect: -0.07 degC per +0.1 canopy fraction. LOW BOUND.
1. World Resources Institute, Cooling Potential of Urban Trees (global meta-analysis): approximately -0.3 degC per +10% canopy. https://www.wri.org/insights/urban-trees-cooling-potential. CENTRAL.
1. Increasing tree canopy lowers urban air temperature by up to 1.5 degC in heat-prone areas (2025). npj Urban Sustainability. DOI 10.1038/s42949-025-00277-x. -0.8 degC per +10% canopy, -1.5 degC per +30%, in heat-prone areas. HIGH BOUND.

**Caveats**

- The literature spans a factor of 11 (0.07 to 0.80 degC per 10% canopy). This is the widest disagreement of any coefficient here and it dominates the uncertainty in any tree-planting estimate.
- The Boston value is the most transferable on every axis that matters - northeastern US, afternoon, air temperature, statistical downscaling over a real city - and it is also the smallest by an order of magnitude. Choosing the central value over it is a deliberate, and arguably generous, choice.
- The npj high bound applies specifically to heat-prone areas, which is what a hotspot is, so it is not obviously inapplicable here.
- Newly planted street trees deliver a fraction of mature-canopy cooling for the first 10-20 years. None of these coefficients model establishment time.

## Air-temperature cooling per +0.1 roof albedo

**Range:** 0.3 / **0.61** / 0.9 degC per +0.10 albedo  ·  high/low spread ×3

- **Measured quantity:** air temperature
- **Time of day:** afternoon (central); summer average (low); summer peak (high)
- **Climate context:** Boston humid continental (central) - closely matches NYC
- **Spatial scale:** neighbourhood to city

**Sources**

1. Smith et al. (2025), Communications Earth & Environment, DOI 10.1038/s43247-025-02462-3. Afternoon marginal effect -0.61 degC per +0.1 albedo, southern New England, 2021-2022. CENTRAL - the best-matched source in this library for climate, season, hour and measured quantity.
1. Santamouris, M. (2014). Cooling the cities - A review of reflective and green roof mitigation technologies to fight heat island and improve comfort in urban environments. Solar Energy 103, 682-703. DOI 10.1016/j.solener.2012.07.003. Reports -0.3 K average ambient and -0.9 K peak ambient per +0.1 city-wide albedo. LOW and HIGH bounds respectively.
1. US EPA, Using Cool Roofs to Reduce Heat Islands. Cited for context only - its headline figures concern roof-surface and indoor temperature, which are NOT interchangeable with ambient air temperature and are deliberately excluded.

**Caveats**

- Indoor and roof-surface effects are much larger than ambient air effects and are frequently conflated in advocacy material. Only ambient air-temperature values are used here.
- Santamouris' figures are for a city-wide albedo change; applying them to a single 100 m cell attributes a mesoscale effect to a local deployment and probably overstates the local result.
- Marginal regression coefficients are being extrapolated to large albedo changes. A dark roof coated white gains roughly +0.4 to +0.5 albedo, which is four to five times the range these coefficients were fitted over.

## Street-level air-temperature cooling per +0.1 roof-area fraction greened

**Range:** 0 / **0.1** / 0.35 degC per +0.10 of roof area converted  ·  low bound is zero

- **Measured quantity:** air temperature at pedestrian level
- **Time of day:** daytime
- **Climate context:** mixed; London modelling study is maritime temperate
- **Spatial scale:** pedestrian level, street canyon

**Sources**

1. Brousse, O. et al. (2024). Cool Roofs Could Be Most Effective at Reducing Outdoor Urban Temperatures in London Compared With Other Roof Top and Vegetation Interventions. Geophysical Research Letters. DOI 10.1029/2024GL109634. Finds cool roofs about -1.2 degC city-wide while green roofs are approximately 0 degC. LOW BOUND.
1. Global investigation of pedestrian-level cooling and energy-saving potentials of green and cool roofs in 43 megacities (2025), Building and Environment. Reports pedestrian-level reductions of about 0.05 degC (Paris) and 0.1 degC (Tokyo). CENTRAL.
1. Reported maxima for intensive green roofs reach about 0.35 degC at pedestrian level. HIGH BOUND.

**Caveats**

- THE SOURCES DISAGREE ON SIGN OF ADVANTAGE. The London modelling study finds green roofs give essentially no street-level cooling and are outperformed by cool roofs; the 43-megacity study finds green roofs beat cool roofs at pedestrian level. Both are retained, and the disagreement is why the low bound is zero.
- A green roof's benefits are largely NOT street-level air temperature: roof surface temperature, building energy use and stormwater retention are much larger effects. Crediting this intervention only with its street-level cooling understates its value while being the correct thing to do for this model, whose target is street-level air temperature.
- At roughly 8x the cost of a cool roof per square metre for a fraction of the street-level cooling, this intervention will rarely be selected on cooling grounds alone. That is a real conclusion, not an artefact.

## Air-temperature cooling per +0.1 pavement albedo

**Range:** 0.08 / **0.15** / 0.5 degC per +0.10 albedo  ·  high/low spread ×6

- **Measured quantity:** air temperature
- **Time of day:** afternoon
- **Climate context:** Pacoima and Phoenix are hot-arid; NYC is humid continental. Transferability is WEAKER than for the roof coefficients.
- **Spatial scale:** neighbourhood, street level

**Sources**

1. Micrometeorological effects and thermal-environmental benefits of cool pavements: findings from a detailed observational field study in Pacoima, California (2024). Environmental Research Communications. DOI 10.1088/2515-7620/ad2a8e. Afternoon air temperature -0.2 degC by direct comparison and -1.2 degC by difference-of-difference; surface temperature 10-13 degC lower; mean radiant temperature 5-7 degC HIGHER at midday.
1. Solar reflective pavements - A policy panacea to heat mitigation? (2020). Environmental Research Letters. DOI 10.1088/1748-9326/ab87d4. The standing critique of pedestrian radiant load.

**Caveats**

- REPORT THIS ALONGSIDE ANY PAVEMENT RECOMMENDATION: reflective pavement lowers air temperature while RAISING mean radiant temperature on the treated surface by 5-7 degC at midday, because it reflects shortwave radiation onto people standing on it. A pedestrian in the middle of a treated street can be less comfortable even though the air is cooler. The same study found no MRT penalty for people on the sidewalk rather than the roadway.
- This model's target is air temperature, so the optimiser sees only the benefit and none of the radiant penalty. Any deployment decision must weigh the MRT effect separately - the model cannot.
- The source deployments are in hot-arid climates. Humid continental transferability is untested.

## Local air-temperature cooling from converting 1,000 m2 to vegetated open space

**Range:** 0 / **0.3** / 1 degC within the treated cell per 1,000 m2 converted  ·  low bound is zero

- **Measured quantity:** air temperature (inferred; much of the source literature is surface temperature)
- **Time of day:** daytime
- **Climate context:** mixed, including tropical sources
- **Spatial scale:** park interior and 50-240 m beyond its edge

**Sources**

1. Park cooling island reviews report PCI of 0.75-6.84 degC with a mean near 2.87 degC, but predominantly from land surface temperature and for parks orders of magnitude larger than a pocket park.
1. A study of size threshold for cooling effect in urban parks (2024), reporting that parks larger than 2 hectares deliver about 1 degC of cooling relative to surroundings, detectable to roughly 50 m.
1. Reported cooling distances range from about 50 m to 240 m depending on park size and vegetation density.

**Caveats**

- SIZE THRESHOLD NOT MET. The documented cooling threshold is about 2 hectares. One deployment unit here is 1,000 m2 = 0.1 hectare, twenty times smaller. The headline PCI values do not transfer, and the high bound of 1.0 degC is set from the 2-hectare result rather than from the 2.87 degC mean.
- Most PCI figures are land surface temperature, which varies far more than air temperature. Using them directly would overstate air-temperature cooling.
- The low bound is zero because a lot at this scale may produce no detectable air-temperature signal at all.
- This is the least transferable coefficient in the library, and it sits on the intervention whose COST is also an assumption (Phase 5). Estimates for pocket parks are the weakest numbers this project produces.

## Anchors that could not be verified

**Claim.** Santamouris (Solar Energy 103, 2014): peak ambient reduction 0.57-2.3 K per 0.1 albedo increase

**Finding.** NOT CONFIRMED. That paper reports -0.3 K for AVERAGE ambient temperature and -0.9 K for PEAK ambient temperature per +0.1 albedo. Repeated searches did not locate a 0.57-2.3 K range in this source.

**Action taken.** The verified 0.3 K and 0.9 K figures are used as the low and high bounds for the cool-roof coefficient. The unverified range is not used anywhere.
