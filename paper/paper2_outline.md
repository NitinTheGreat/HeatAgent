# Second paper — outline, not a draft

The domain findings do not fit in the ISC2 paper, and compressing them there would weaken
both. This is an outline for a separate systems/domain paper. **No text is drafted here
deliberately** — the point is to record what evidence exists and what each venue would still
require.

---

## Working title

*What a Heat-Mitigation Planner Actually Learns from Its Own Model: Spatial Validation,
Attribution Ceilings, and Coefficient-Driven Allocation in New York City*

## The argument

A city-scale UHI mitigation planner is usually presented as an optimisation problem. Built
carefully, it turns out to be dominated by three things that are not the optimisation: how the
model is validated, how much of the modelled heat is actionable at all, and which literature
coefficients were adopted. Each is measurable, and each changes what a planner should conclude.

## Contributions

1. **Spatial-CV leakage measured across six model families.** Random splitting inflates $R^2$
   for all six, the inflation grows with model flexibility (random forest 0.941 → 0.406), and
   the model ranking is not preserved. A practitioner selecting on random-split scores selects
   a different model. *Evidence: Phases 3–4, `docs/model_results.json`,
   `docs/deep_results.json`.*

2. **An 18.2% actionable ceiling.** Decomposing attribution into features a city can change
   and features it cannot leaves ~18% reachable, and that ceiling binds on 96% of funded
   selections. Cooling estimates should be read against the ceiling, not against elimination.
   *Evidence: Phases 5–6, `docs/impact_results.json`.*

3. **An 8.3× concentration with an equity reading.** 14.9% of Bronx cells are hotspots against
   1.8% of Manhattan cells. The optimiser is blind to this; it allocates on cost-effectiveness
   and reproduces the concentration without ever representing it.
   *Evidence: `docs/hotspot_summary.json`.*

4. **Allocation is decided by the coefficient library, not the optimiser.** Sensitivity
   analysis names a single cost assumption — the low-end pocket-park cost — as dominant, and
   the strategy bands overlap across most of the budget range. *Evidence: Phase 6,
   `docs/sensitivity.png`, `docs/coefficients_table.md`.*

5. **A coefficient library with its disagreements preserved.** Five interventions, each with
   low/central/high bounds, sources and caveats, including a factor-of-eleven spread on tree
   canopy where the best-matched source gives the smallest value — and one anchor from the
   project's own brief that could not be located in the paper it was attributed to and was
   excluded. *Evidence: `docs/coefficients_table.md`.*

## Structure

I Introduction · II Study area and data · III Features · IV Prediction and spatial validation ·
V Hotspots and the attribution ceiling · VI Applicability and allocation · VII Impact under
coefficient uncertainty · VIII Equity · IX Limitations · X Conclusion

## Candidate venues

| Venue | Fit | What it would still need |
|---|---|---|
| *Sustainable Cities and Society* | Strong — publishes exactly this mix | Deeper equity treatment; census/demographic overlay we have not built |
| *Urban Climate* | Strong — methodological UHI work | More defensible index→temperature conversion, or drop °C and report in index units |
| *Computers, Environment and Urban Systems* | Good — the spatial-CV result is the draw | Extend leakage analysis to a second city to show it is not NYC-specific |
| *Landscape and Urban Planning* | Moderate | Would want intervention realism: ownership, permitting, planting feasibility |
| *Environmental Research: Infrastructure and Sustainability* | Moderate | Would want at least indicative field validation |

## Additional work required, in priority order

1. **A second city.** The leakage result is the most transferable contribution and currently
   rests on one study area. A second city with public ground truth would make it a finding
   about the method rather than about New York.
2. **Equity overlay.** The 8.3× concentration invites a distributional analysis, and we have
   none. Joining hotspots to demographic data is the single highest-value addition.
3. **Conversion honesty.** Either fit a defensible surface→air relationship or abandon °C and
   report in index units. The current conversion ($R^2 = 0.175$, known upward bias) is the
   weakest link in every downstream number.
4. **Establishment time.** No coefficient models the 10–20 years a street tree takes to
   deliver mature canopy cooling. A planner comparing trees against roofs on a 5-year budget
   cycle is being misled by every tree number in the library.
5. **Anthropogenic heat.** Steam, air-conditioning exhaust and subway venting are absent from
   the feature set and are plausibly large in Manhattan specifically — which is where the
   model finds the fewest hotspots. This is a candidate explanation for the concentration
   result and it is untested.

## Relationship to the ISC2 paper

No overlap in contribution. The ISC2 paper uses the pipeline as a substrate and argues about
verification of LLM output; this paper argues about the pipeline itself. The shared material
is the system description, which should be written differently for each — compact context
there, the object of study here. **Both papers must cite the same dataset licence position**
(see `CHECKLIST.md`).
