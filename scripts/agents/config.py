"""Phase 7 configuration."""

from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

DOCS_DIR = REPO_ROOT / "docs"
AGENT_DIR = DOCS_DIR / "agent_runs"
LEDGER_DIR = AGENT_DIR / "ledgers"
BRIEFING_DIR = AGENT_DIR / "briefings"
WEB_LAYERS_DIR = REPO_ROOT / "web" / "layers"

GUARDRAIL_LOG = AGENT_DIR / "guardrail_log.json"
EVAL_QUERIES_JSON = AGENT_DIR / "eval_queries.json"
AGENT_RESPONSES_JSON = WEB_LAYERS_DIR / "agent_responses.json"

# --------------------------------------------------------------------------
# LLM backend
# --------------------------------------------------------------------------
# The agentic layer is backend-pluggable on purpose. `template` is deterministic
# and needs no API key, so the whole graph — routing, tools, provenance,
# guardrails, RAG — is runnable and testable offline. `anthropic` activates when
# a key is present.
#
# The orchestrate-not-compute rule holds either way: prose is composed from
# structured tool output, and guardrails audit every number against the ledger
# regardless of which backend produced the words.
LLM_BACKEND = os.environ.get("HEATAGENT_LLM_BACKEND", "auto")   # auto|template|anthropic
ANTHROPIC_MODEL = os.environ.get("HEATAGENT_MODEL", "claude-sonnet-4-5")
# 1400 is what every Phase 7.1 measured condition ran at; overridable so the
# truncation confound can be tested without editing code. Kimi hit this cap on
# 81% of its calls and had briefings cut mid-sentence, so its results are
# measured on partly severed text. See PHASE7_1_REPORT §5.
LLM_MAX_TOKENS = int(os.environ.get("HEATAGENT_MAX_TOKENS", "1400"))
LLM_TEMPERATURE = 0.0    # determinism matters more than variety here


def resolve_backend() -> str:
    if LLM_BACKEND != "auto":
        return LLM_BACKEND
    return "anthropic" if os.environ.get("ANTHROPIC_API_KEY") else "template"


# --------------------------------------------------------------------------
# Retrieval
# --------------------------------------------------------------------------
KNOWLEDGE_SOURCES = [
    DOCS_DIR / "coefficients_table.md",
    DOCS_DIR / "PHASE6_REPORT.md",
    DOCS_DIR / "PHASE5_REPORT.md",
    DOCS_DIR / "PHASE3_REPORT.md",
    DOCS_DIR / "PHASE4_REPORT.md",
    DOCS_DIR / "PHASE2_REPORT.md",
]
RETRIEVAL_TOP_K = 3
MIN_RETRIEVAL_SCORE = 0.04

# --------------------------------------------------------------------------
# Facts every agent must respect. Guardrails enforce these.
# --------------------------------------------------------------------------
ACTIONABLE_SHARE = 0.182
DEFAULT_BUDGET_USD = 10_000_000
AVAILABLE_BUDGETS = [1_000_000, 5_000_000, 10_000_000, 25_000_000]
STRATEGIES = ["naive", "greedy", "optimized"]

FORBIDDEN_CLAIM_PATTERNS = [
    # Claiming validation that does not exist
    (r"\b(field[- ]validated|field[- ]tested|validated in the field|"
     r"measured on the ground|verified by measurement)\b",
     "claims field validation; none exists"),
    # Promising realised outcomes
    (r"\b(will (?:reduce|lower|cool|drop)|guarantee[sd]?|guaranteed|"
     r"is expected to deliver|will deliver|ensures?)\b",
     "promises a realised outcome; the system prioritises, it does not predict outcomes"),
    # Claiming elimination
    (r"\b(eliminat\w+|remove[sd]? the hotspot|no longer a hotspot|"
     r"solve[sd]? the heat|fix(?:es|ed)? the problem)\b",
     "claims elimination; only ~18% of a hotspot's heat is addressable"),
    # Certainty language on estimates
    (r"\b(precisely|exactly|certainly|definitely) (?:\d|cool|reduce)",
     "overstates certainty on a literature-transferred estimate"),
]

# Albedo may be discussed as a Phase 2 finding, but never used to justify a
# cool-roof recommendation.
ALBEDO_JUSTIFICATION_PATTERNS = [
    (r"albedo[^.]{0,80}\b(because|therefore|so we|justifies|recommend|warrants)\b",
     "uses an albedo feature to justify an intervention"),
    (r"\b(because|since)[^.]{0,60}\balbedo (?:is|was) (?:low|high)\b",
     "justifies an intervention from measured albedo, which is shadow-confounded"),
]
