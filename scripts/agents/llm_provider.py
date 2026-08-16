"""One interface, four backends, selected by a single environment variable.

    LLM_PROVIDER = claude | gemini | kimi | template

Calling code never learns which provider is active. `generate()` takes a system
prompt and a user prompt and returns text; everything else — SDK differences,
retries, token accounting, cost — is handled here.

**`template` is a first-class backend, not a fallback.** It is the deterministic
control condition Phase 8 compares against, so it must be selectable
deliberately and must never be arrived at by accident.

**Missing keys fail loudly.** If `LLM_PROVIDER=gemini` and `GEMINI_API_KEY` is
unset, this raises and names the variable. It does *not* quietly fall back to
template: a silent fallback would make a Phase 8 run look like a live-model
result while actually measuring the template, and nobody would notice.

**Keys are never logged.** The run log records provider, model, token counts,
latency and cost — never the key. `redact()` scrubs anything key-shaped out of
error messages before they are surfaced or stored, because SDK exceptions
sometimes echo the credential back.
"""

from __future__ import annotations

import json
import os
import random
import re
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field, asdict
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
RUN_LOG = REPO_ROOT / "docs" / "agent_runs" / "llm_calls.jsonl"

# --------------------------------------------------------------------------
# .env loading
# --------------------------------------------------------------------------
def load_env(path: Path | None = None) -> None:
    """Load .env if python-dotenv is available. Existing env vars win."""
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv(path or (REPO_ROOT / ".env"), override=False)


load_env()

# --------------------------------------------------------------------------
# Secret redaction
# --------------------------------------------------------------------------
# Anthropic sk-ant-…, Google AIza…, OpenAI-compatible sk-…
_KEY_SHAPES = re.compile(
    r"(sk-ant-[A-Za-z0-9_\-]{8,}|AIza[A-Za-z0-9_\-]{20,}|sk-[A-Za-z0-9_\-]{16,})")


def redact(text: str) -> str:
    """Strip anything key-shaped. Applied to every error before it escapes."""
    if not text:
        return text
    return _KEY_SHAPES.sub("[REDACTED-KEY]", str(text))


# --------------------------------------------------------------------------
# Cost table (USD per million tokens). Approximate published list prices;
# used only to give the validation run an order-of-magnitude cost figure.
# --------------------------------------------------------------------------
PRICING = {
    "claude-haiku-4-5-20251001": (1.00, 5.00),
    "claude-sonnet-4-5":         (3.00, 15.00),
    "gemini-3-flash-preview":    (0.30, 2.50),
    "gemini-2.5-flash":          (0.30, 2.50),
    "kimi-k2.5":                 (0.60, 2.50),
    "kimi-k2.6":                 (0.60, 2.50),
    "kimi-k3":                   (0.60, 2.50),
    "_default":                  (1.00, 5.00),
}


def estimate_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    inp, out = PRICING.get(model, PRICING["_default"])
    return (prompt_tokens / 1e6) * inp + (completion_tokens / 1e6) * out


# --------------------------------------------------------------------------
# Call record
# --------------------------------------------------------------------------
@dataclass
class CallRecord:
    provider: str
    model: str
    ok: bool
    latency_ms: float
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cost_usd: float = 0.0
    attempts: int = 1
    error: str | None = None
    tag: str = ""
    forced_temperature: float | None = None
    # Truncated output is not an error — the SDK returns it happily — but it is
    # never a valid briefing. Phase 7.1 found gemini cut mid-number ("-73.92858"
    # arriving as "-7"), which the guardrail then flagged as an unsourced figure.
    # A fabrication and a severed number are different defects and must not be
    # counted as the same one, so truncation is recorded at the point it happens.
    truncated: bool = False
    thinking_tokens: int = 0

    def as_dict(self) -> dict:
        payload = asdict(self)
        payload["at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        if payload.get("error"):
            payload["error"] = redact(payload["error"])
        return payload


_CALLS: list[CallRecord] = []


def _log(record: CallRecord) -> None:
    _CALLS.append(record)
    RUN_LOG.parent.mkdir(parents=True, exist_ok=True)
    with RUN_LOG.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record.as_dict()) + "\n")


def call_records() -> list[CallRecord]:
    return list(_CALLS)


def reset_records() -> None:
    _CALLS.clear()


# --------------------------------------------------------------------------
# Errors
# --------------------------------------------------------------------------
class ProviderError(RuntimeError):
    """Raised with the key already redacted."""

    def __init__(self, message: str):
        super().__init__(redact(message))


class MissingKeyError(ProviderError):
    pass


# --------------------------------------------------------------------------
# Retry
# --------------------------------------------------------------------------
MAX_ATTEMPTS = 4
BASE_DELAY_S = 1.5
TRANSIENT_MARKERS = (
    "rate limit", "rate_limit", "429", "overloaded", "529", "503", "502", "500",
    "timeout", "timed out", "connection", "temporarily", "unavailable",
    # Added in Phase 9. The list above matched "connection" but not
    # "ConnectError", and matched nothing in an SSL EOF, so a run lost 20 of 132
    # rows to network blips that were never retried once — `attempts=1` on every
    # one. The arm that makes an extra call per query absorbed all of them, and
    # reporting that would have charged a client-side retry bug to LLM routing.
    "connecterror", "getaddrinfo", "ssl", "eof occurred", "broken pipe",
    "reset by peer", "temporarily unavailable", "remote end closed",
)


def _is_transient(exc: Exception) -> bool:
    text = f"{type(exc).__name__} {exc}".lower()
    return any(marker in text for marker in TRANSIENT_MARKERS)


# --------------------------------------------------------------------------
# Interface
# --------------------------------------------------------------------------
class LLMProvider(ABC):
    name: str = "abstract"
    needs_key: str | None = None

    def __init__(self, model: str | None = None):
        self.model = model or self.default_model()
        # Set by _generate on each call; read by generate() when it logs.
        self.last_truncated = False
        self.last_thinking_tokens = 0

    @staticmethod
    def default_model() -> str:
        return ""

    def require_key(self) -> str:
        if self.needs_key is None:
            return ""
        value = os.environ.get(self.needs_key, "").strip()
        if not value:
            raise MissingKeyError(
                f"provider '{self.name}' needs {self.needs_key}, which is not set. "
                f"Add it to .env (see .env.example), or set LLM_PROVIDER=template "
                f"to use the deterministic backend deliberately."
            )
        return value

    @abstractmethod
    def _generate(self, system_prompt: str, user_prompt: str, **kwargs) -> tuple[str, int, int]:
        """Return (text, prompt_tokens, completion_tokens)."""

    def generate(self, system_prompt: str, user_prompt: str, tag: str = "",
                 **kwargs) -> str:
        """Generate with retry, logging, and redaction. Never leaks the key."""
        last: Exception | None = None
        for attempt in range(1, MAX_ATTEMPTS + 1):
            started = time.perf_counter()
            self.last_truncated, self.last_thinking_tokens = False, 0
            try:
                text, prompt_tokens, completion_tokens = self._generate(
                    system_prompt, user_prompt, **kwargs)
                latency = (time.perf_counter() - started) * 1000
                _log(CallRecord(
                    provider=self.name, model=self.model, ok=True,
                    latency_ms=round(latency, 1), prompt_tokens=prompt_tokens,
                    completion_tokens=completion_tokens,
                    cost_usd=round(estimate_cost(self.model, prompt_tokens,
                                                 completion_tokens), 6),
                    attempts=attempt, tag=tag,
                    forced_temperature=getattr(self, "forced_temperature", None),
                    truncated=self.last_truncated,
                    thinking_tokens=self.last_thinking_tokens,
                ))
                return text
            except Exception as exc:          # noqa: BLE001 — re-raised below
                last = exc
                latency = (time.perf_counter() - started) * 1000
                transient = _is_transient(exc)
                if not transient or attempt == MAX_ATTEMPTS:
                    _log(CallRecord(
                        provider=self.name, model=self.model, ok=False,
                        latency_ms=round(latency, 1), attempts=attempt,
                        error=f"{type(exc).__name__}: {exc}", tag=tag,
                    ))
                    raise ProviderError(
                        f"{self.name} failed after {attempt} attempt(s): "
                        f"{type(exc).__name__}: {exc}") from None
                delay = BASE_DELAY_S * (2 ** (attempt - 1)) + random.uniform(0, 0.4)
                time.sleep(delay)
        raise ProviderError(f"{self.name} exhausted retries: {last}")


# --------------------------------------------------------------------------
# Concrete providers
# --------------------------------------------------------------------------
class ClaudeProvider(LLMProvider):
    name = "claude"
    needs_key = "ANTHROPIC_API_KEY"

    @staticmethod
    def default_model() -> str:
        return os.environ.get("CLAUDE_MODEL", "claude-haiku-4-5-20251001")

    def _generate(self, system_prompt, user_prompt, **kwargs):
        import anthropic
        client = anthropic.Anthropic(api_key=self.require_key())
        message = client.messages.create(
            model=self.model,
            max_tokens=kwargs.get("max_tokens", 1400),
            temperature=kwargs.get("temperature", 0.0),
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        text = "".join(b.text for b in message.content
                       if getattr(b, "type", "") == "text").strip()
        usage = getattr(message, "usage", None)
        self.last_truncated = getattr(message, "stop_reason", "") == "max_tokens"
        return (text,
                getattr(usage, "input_tokens", 0) or 0,
                getattr(usage, "output_tokens", 0) or 0)


class GeminiProvider(LLMProvider):
    name = "gemini"
    needs_key = "GEMINI_API_KEY"

    @staticmethod
    def default_model() -> str:
        return os.environ.get("GEMINI_MODEL", "gemini-3-flash-preview")

    # Gemini 3 counts *thinking* tokens against max_output_tokens but reports
    # them separately from candidates_token_count. On this task it spent the
    # entire budget reasoning — 1342 thinking tokens against 54 visible ones at a
    # 1400 cap — and the visible answer was cut mid-token. Raising the cap does
    # not help: at 6000 it thought for 5759. The only fix is to cap the thinking
    # itself, which is what GEMINI_THINKING_BUDGET does.
    #
    # It is unset by default, deliberately: Phase 7.1's three measured conditions
    # all ran without it, and switching a provider's generation behaviour partway
    # through would make those conditions incomparable. See PHASE7_1_REPORT §5.
    def _generate(self, system_prompt, user_prompt, **kwargs):
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=self.require_key())
        config = dict(
            system_instruction=system_prompt,
            temperature=kwargs.get("temperature", 0.0),
            max_output_tokens=kwargs.get("max_tokens", 1400),
        )
        budget = os.environ.get("GEMINI_THINKING_BUDGET", "").strip()
        if budget:
            config["thinking_config"] = types.ThinkingConfig(
                thinking_budget=int(budget))

        response = client.models.generate_content(
            model=self.model, contents=user_prompt,
            config=types.GenerateContentConfig(**config),
        )
        text = (response.text or "").strip()
        usage = getattr(response, "usage_metadata", None)
        candidates = getattr(response, "candidates", None) or []
        if candidates:
            self.last_truncated = str(
                getattr(candidates[0], "finish_reason", "")).endswith("MAX_TOKENS")
        self.last_thinking_tokens = getattr(usage, "thoughts_token_count", 0) or 0
        return (text,
                getattr(usage, "prompt_token_count", 0) or 0,
                getattr(usage, "candidates_token_count", 0) or 0)


class KimiProvider(LLMProvider):
    """Moonshot's OpenAI-compatible endpoint."""

    name = "kimi"
    needs_key = "KIMI_API_KEY"

    @staticmethod
    def default_model() -> str:
        return os.environ.get("KIMI_MODEL", "kimi-k2.5")

    # Some Moonshot models reject any temperature but 1 ("invalid temperature:
    # only 1 is allowed for this model"). Rather than silently swapping to an
    # older model, the request is retried at the permitted value and the fact is
    # recorded — a provider that cannot run at temperature 0 is a real finding
    # for the determinism probe, not something to paper over.
    forced_temperature: float | None = None

    def _generate(self, system_prompt, user_prompt, **kwargs):
        from openai import OpenAI
        client = OpenAI(
            api_key=self.require_key(),
            base_url=os.environ.get("KIMI_BASE_URL", "https://api.moonshot.ai/v1"),
        )
        requested = kwargs.get("temperature", 0.0)

        def call(temperature: float):
            return client.chat.completions.create(
                model=self.model,
                temperature=temperature,
                max_tokens=kwargs.get("max_tokens", 1400),
                messages=[{"role": "system", "content": system_prompt},
                          {"role": "user", "content": user_prompt}],
            )

        try:
            response = call(requested)
        except Exception as exc:
            if "only 1 is allowed" not in str(exc).lower():
                raise
            self.forced_temperature = 1.0
            response = call(1.0)
        choice = response.choices[0]
        text = (choice.message.content or "").strip()
        usage = getattr(response, "usage", None)
        self.last_truncated = getattr(choice, "finish_reason", "") == "length"
        return (text,
                getattr(usage, "prompt_tokens", 0) or 0,
                getattr(usage, "completion_tokens", 0) or 0)


class TemplateProvider(LLMProvider):
    """Deterministic control. No API, no key, no network.

    `generate` is never called on this provider — the template backend renders
    prose structurally rather than generating it (see backends.py). It exists
    here so `LLM_PROVIDER=template` is a deliberate, first-class selection.
    """

    name = "template"
    needs_key = None

    @staticmethod
    def default_model() -> str:
        return "deterministic-template"

    def _generate(self, system_prompt, user_prompt, **kwargs):
        return ("", 0, 0)


PROVIDERS = {
    "claude": ClaudeProvider,
    "gemini": GeminiProvider,
    "kimi": KimiProvider,
    "template": TemplateProvider,
}

# Legacy Phase 7 names, so existing scripts keep working.
ALIASES = {"anthropic": "claude", "auto": None}


# --------------------------------------------------------------------------
# Selection
# --------------------------------------------------------------------------
def resolve_provider_name(override: str | None = None) -> tuple[str, str]:
    """(provider, where-it-came-from). LLM_PROVIDER wins; legacy name falls back."""
    if override:
        return _normalise(override), "--provider flag"

    value = os.environ.get("LLM_PROVIDER", "").strip()
    if value:
        return _normalise(value), "LLM_PROVIDER"

    legacy = os.environ.get("HEATAGENT_LLM_BACKEND", "").strip()
    if legacy:
        name = _normalise(legacy)
        if name is None:
            name = "claude" if os.environ.get("ANTHROPIC_API_KEY") else "template"
            return name, "HEATAGENT_LLM_BACKEND=auto (legacy)"
        return name, "HEATAGENT_LLM_BACKEND (legacy)"

    return "template", "default (no LLM_PROVIDER set)"


def _normalise(value: str) -> str | None:
    lowered = value.strip().lower()
    if lowered in ALIASES:
        return ALIASES[lowered]
    if lowered not in PROVIDERS:
        raise ProviderError(
            f"unknown provider '{value}'. Valid: {', '.join(sorted(PROVIDERS))}.")
    return lowered


def get_provider(override: str | None = None, model: str | None = None,
                 verbose: bool = True) -> LLMProvider:
    name, source = resolve_provider_name(override)
    provider = PROVIDERS[name](model=model)
    if provider.needs_key:
        provider.require_key()          # fail now, loudly, not mid-run
    if verbose:
        print(f"LLM provider: {name} (model {provider.model}) — selected via {source}")
    return provider


def summarise_calls() -> dict:
    records = call_records()
    ok = [r for r in records if r.ok]
    return {
        "calls": len(records),
        "ok": len(ok),
        "failed": len(records) - len(ok),
        "prompt_tokens": sum(r.prompt_tokens for r in ok),
        "completion_tokens": sum(r.completion_tokens for r in ok),
        "total_cost_usd": round(sum(r.cost_usd for r in ok), 6),
        "mean_latency_ms": round(sum(r.latency_ms for r in ok) / len(ok), 1) if ok else 0.0,
        "retries": sum(r.attempts - 1 for r in records),
        "truncated_calls": sum(1 for r in ok if r.truncated),
        "thinking_tokens": sum(r.thinking_tokens for r in ok),
    }


# --------------------------------------------------------------------------
# Connectivity check
# --------------------------------------------------------------------------
def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", default=None)
    parser.add_argument("--all", action="store_true",
                        help="probe every provider that has a key configured")
    args = parser.parse_args()

    names = list(PROVIDERS) if args.all else [resolve_provider_name(args.provider)[0]]

    print(f"{'provider':<10s} {'model':<32s} {'status':<10s} {'ms':>7s} {'tok':>9s}  note")
    print("-" * 96)
    failures = 0
    for name in names:
        provider = PROVIDERS[name]()
        if provider.needs_key and not os.environ.get(provider.needs_key, "").strip():
            print(f"{name:<10s} {provider.model:<32s} {'no key':<10s} {'-':>7s} {'-':>9s}  "
                  f"{provider.needs_key} not set")
            continue
        if name == "template":
            print(f"{name:<10s} {provider.model:<32s} {'ok':<10s} {'0':>7s} {'0':>9s}  "
                  f"deterministic, no API")
            continue
        try:
            started = time.perf_counter()
            text = provider.generate(
                "Reply with exactly the word: ready",
                "Say ready.", tag="connectivity", max_tokens=16)
            latency = (time.perf_counter() - started) * 1000
            record = call_records()[-1]
            print(f"{name:<10s} {provider.model:<32s} {'ok':<10s} {latency:7.0f} "
                  f"{record.prompt_tokens + record.completion_tokens:>9d}  "
                  f"{text[:28]!r}")
        except ProviderError as exc:
            failures += 1
            print(f"{name:<10s} {provider.model:<32s} {'FAILED':<10s} {'-':>7s} {'-':>9s}  "
                  f"{str(exc)[:52]}")

    if len(names) > 1:
        print(f"\n{json.dumps(summarise_calls())}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
