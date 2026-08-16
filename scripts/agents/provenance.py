"""Provenance ledger — every number an agent shows must be traceable to a tool call.

This is the structural defence against hallucination, and it is the reason the
agentic layer can be defended as a research contribution rather than dismissed as
a wrapper. The rule it enforces:

    A number may appear in agent output only if some tool returned it.

The ledger records each call — tool, parameters, timestamp, duration, and every
scalar in the returned structure, flattened to a dotted path. `contains_value`
then answers "did any tool actually produce this figure?", which is what
`guardrails.numeric_fidelity` uses to audit generated prose.

Values are indexed at several rounding precisions because prose legitimately says
"87 °C" for 87.54. What prose may *not* do is state a number no tool produced, or
restate one at a precision the tool never returned — both are caught.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import dataclass, field, asdict
from typing import Any

# Prose may round; these are the precisions a number is allowed to appear at.
ALLOWED_PRECISIONS = (0, 1, 2, 3, 4, 5, 6)

# The canonical "this is a number" pattern, defined here and imported by
# guardrails so that indexing and checking cannot drift apart. A number is
# indexed out of a tool-returned string if and only if the guardrail would count
# that same substring as a number in prose — symmetry by construction.
NUMBER_PATTERN = re.compile(
    r"(?<![\w.])(-?\d{1,3}(?:,\d{3})+(?:\.\d+)?|-?\d+\.\d+|-?\d+)(?![\w])")

_TOKEN = re.compile(r"\S+")

# An ordinal suffix belongs to the number, not to the text after it. Without
# this, "the 99.9th percentile" was read as the number 99 — because the pattern
# refuses "99.9" when a word character follows, then settles for "99" before the
# decimal point. The ledger held 99.9 and not 99, so a correctly sourced claim
# was reported as unsourced, naming a number the briefing never contained.
_ORDINAL_SUFFIX = re.compile(r"(?<=\d)(st|nd|rd|th)\b", re.IGNORECASE)


def _is_identifier(token: str) -> bool:
    """A DOI, URL or path — an address, not a quantity.

    "10.1038/s43247-025-02462-3" contains the digit runs 1038, 25 and 2462, each
    of which the number pattern happily matches because a hyphen is not a word
    character. Indexing those would hand a model a pool of meaningless digits it
    could restate as findings; checking them would fail a briefing for correctly
    quoting a citation. Neither is wanted, so identifiers are invisible to both
    sides — which only holds because both sides call `iter_numbers`.
    """
    return "/" in token or "\\" in token


def iter_numbers(text: str):
    """Yield (literal, offset) for every number in `text` that is a quantity."""
    for token in _TOKEN.finditer(text):
        chunk = token.group(0)
        if _is_identifier(chunk):
            continue
        # Blank the suffix rather than delete it, so offsets stay exact and the
        # excerpt a violation quotes still points at the right place.
        chunk = _ORDINAL_SUFFIX.sub(lambda m: " " * len(m.group(0)), chunk)
        for match in NUMBER_PATTERN.finditer(chunk):
            yield match.group(1), token.start() + match.start()


def _flatten(value: Any, prefix: str = "") -> dict[str, Any]:
    """Flatten nested structures to dotted paths, keeping scalars only."""
    out: dict[str, Any] = {}
    if isinstance(value, dict):
        for key, item in value.items():
            out.update(_flatten(item, f"{prefix}.{key}" if prefix else str(key)))
    elif isinstance(value, (list, tuple)):
        for i, item in enumerate(value):
            out.update(_flatten(item, f"{prefix}[{i}]"))
    elif isinstance(value, bool):
        out[prefix] = value
    elif isinstance(value, (int, float)) and value == value:  # exclude NaN
        out[prefix] = float(value)
    elif isinstance(value, str):
        out[prefix] = value
    return out


@dataclass
class ToolCall:
    call_id: str
    tool: str
    params: dict
    started: str
    duration_ms: float
    value_paths: dict[str, Any]
    error: str | None = None

    def numeric_values(self) -> list[float]:
        return [v for v in self.value_paths.values() if isinstance(v, float)]

    def summary(self) -> dict:
        return {
            "call_id": self.call_id,
            "tool": self.tool,
            "params": self.params,
            "started": self.started,
            "duration_ms": round(self.duration_ms, 1),
            "n_values": len(self.value_paths),
            "error": self.error,
        }


@dataclass
class Ledger:
    """Append-only record of every tool call made while answering one query."""

    query: str = ""
    calls: list[ToolCall] = field(default_factory=list)
    _index: dict[str, set[str]] = field(default_factory=dict, repr=False)

    def record(self, tool: str, params: dict, result: Any,
               duration_ms: float, error: str | None = None) -> ToolCall:
        paths = _flatten(result) if error is None else {}
        payload = json.dumps(sorted(paths.items()), default=str, sort_keys=True)
        call_id = f"{tool}-{hashlib.sha256(payload.encode()).hexdigest()[:8]}"

        call = ToolCall(
            call_id=call_id, tool=tool, params=_json_safe(params),
            started=time.strftime("%Y-%m-%dT%H:%M:%S"),
            duration_ms=duration_ms, value_paths=paths, error=error,
        )
        self.calls.append(call)

        for path, value in paths.items():
            if isinstance(value, float):
                for key in self._number_keys(value):
                    self._index.setdefault(key, set()).add(f"{call_id}:{path}")
            elif isinstance(value, str):
                # Numbers embedded in strings a tool returned are traceable too.
                # A unit label like "1,000 m2 of roof" is definitional, not a
                # claim, and flagging the 1,000 inside it as unsourced was a
                # false positive — it did come from a tool, just as text.
                for literal, _ in iter_numbers(value):
                    try:
                        number = float(literal.replace(",", ""))
                    except ValueError:
                        continue
                    for key in self._number_keys(number):
                        self._index.setdefault(key, set()).add(f"{call_id}:{path}")
        return call

    @staticmethod
    def _number_keys(value: float) -> list[str]:
        keys = []
        for precision in ALLOWED_PRECISIONS:
            keys.append(f"{round(value, precision):.{precision}f}")
        # Also index the integer-with-separators form prose tends to use.
        if abs(value) >= 1000:
            keys.append(f"{value:,.0f}")
        return keys

    def contains_value(self, text_number: str) -> list[str]:
        """Sources for a number as written, or [] if no tool produced it."""
        cleaned = text_number.replace(",", "").strip()
        try:
            value = float(cleaned)
        except ValueError:
            return []
        for precision in ALLOWED_PRECISIONS:
            key = f"{round(value, precision):.{precision}f}"
            if key in self._index:
                return sorted(self._index[key])
        return []

    def tools_used(self) -> list[str]:
        return sorted({c.tool for c in self.calls})

    def as_dict(self) -> dict:
        return {
            "query": self.query,
            "n_calls": len(self.calls),
            "tools_used": self.tools_used(),
            "calls": [
                {**c.summary(),
                 # Full value map so a reader can trace any figure to its path.
                 "values": {k: v for k, v in c.value_paths.items()
                            if isinstance(v, (float, bool))}}
                for c in self.calls
            ],
        }

    def save(self, path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.as_dict(), indent=2, default=str),
                        encoding="utf-8")


def _json_safe(value: Any) -> Any:
    try:
        json.dumps(value)
        return value
    except (TypeError, ValueError):
        return str(value)


def traced(ledger: Ledger):
    """Decorator factory: run a tool and record it in `ledger`."""
    def wrap(fn):
        def inner(*args, **kwargs):
            started = time.perf_counter()
            try:
                result = fn(*args, **kwargs)
            except Exception as exc:
                ledger.record(fn.__name__, kwargs or {"args": args}, None,
                              (time.perf_counter() - started) * 1000,
                              error=f"{type(exc).__name__}: {exc}")
                raise
            ledger.record(fn.__name__, kwargs or {"args": args}, result,
                          (time.perf_counter() - started) * 1000)
            return result
        inner.__name__ = fn.__name__
        inner.__doc__ = fn.__doc__
        return inner
    return wrap
