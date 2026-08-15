"""Phase 6 configuration."""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

PROCESSED = REPO_ROOT / "data" / "processed"
IMPACT_CSV = PROCESSED / "impact_estimates.csv"
RECOMMENDATIONS_REAL_CSV = PROCESSED / "recommendations_real.csv"

DOCS_DIR = REPO_ROOT / "docs"
CONVERSION_JSON = DOCS_DIR / "index_degc_conversion.json"
COEFFICIENTS_TABLE_MD = DOCS_DIR / "coefficients_table.md"
COST_BENEFIT_REAL_PNG = DOCS_DIR / "cost_benefit_curve_real.png"
SENSITIVITY_PNG = DOCS_DIR / "sensitivity.png"
IMPACT_RESULTS_JSON = DOCS_DIR / "impact_results.json"
SENSITIVITY_JSON = DOCS_DIR / "sensitivity_results.json"

WEB_LAYERS_DIR = REPO_ROOT / "web" / "layers"

# --------------------------------------------------------------------------
# Physical translation assumptions
# --------------------------------------------------------------------------
CELL_AREA_M2 = 10_000.0        # a 100 m prediction-grid cell

# Canopy area delivered by one mature street tree. NYC street trees are pruned
# for clearance and sit in constrained pits; 30 m2 is a mid-range mature crown
# projection for that context. ASSUMPTION, not a measurement.
TREE_CANOPY_AREA_M2 = 30.0

# Albedo change achieved by each surface treatment. Both are conservative
# mid-range values for a coating over an aged dark surface.
COOL_ROOF_ALBEDO_GAIN = 0.40       # dark membrane ~0.10 -> white coating ~0.50
COOL_PAVEMENT_ALBEDO_GAIN = 0.15   # aged asphalt ~0.12 -> sealant ~0.27

# --------------------------------------------------------------------------
# Diminishing returns
# --------------------------------------------------------------------------
# Cooling saturates: the tenth tree on a block adds less than the first, and a
# cell has finite treatable area. Modelled as effect * (1 - exp(-k * f)) / (1 - exp(-k))
# where f is the fraction of the cell's capacity deployed. k sets the curvature;
# k -> 0 approaches linear, larger k saturates sooner. ASSUMED FORM, not measured.
SATURATION_K = 2.0

# --------------------------------------------------------------------------
# Actionable ceiling (Phase 5 finding)
# --------------------------------------------------------------------------
# Only ~18.2% of the model's attribution for a hotspot sits in features a city
# can change. Total estimated cooling for a cell is capped at that share of the
# cell's own excess over the study-area mean.
ACTIONABLE_SHARE = 0.182
STUDY_MEAN_INDEX = 1.0
ENFORCE_CEILING = True

# --------------------------------------------------------------------------
# Uncertainty combination
# --------------------------------------------------------------------------
# Coefficient bounds and conversion bounds are combined CONSERVATIVELY (worst
# with worst, best with best) rather than by independent propagation. They are
# not independent - both derive from the same shortage of local measurement -
# and for a decision-support tool a wider honest band beats a narrower assumed one.
UNCERTAINTY_COMBINATION = "conservative"

BUDGET_SWEEP_USD = [1_000_000, 5_000_000, 10_000_000, 25_000_000]
SENSITIVITY_BUDGET_USD = 10_000_000
