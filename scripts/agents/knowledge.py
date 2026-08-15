"""Retrieval over the project's own documentation, so explanations are grounded.

When an agent says *why* an intervention was or was not recommended, that
reasoning must come from this project's documented findings — not from the
language model's general knowledge about urban heat. The model may know plenty
about cool roofs; what it does not know is what *this* study found, which
coefficient was used, or which cost figure was an assumption. Ungrounded
plausible-sounding reasoning is precisely the failure mode this layer exists to
prevent.

**Retrieval method.** Deliberately not embeddings. The corpus is a handful of
Markdown reports written by this project, the vocabulary is narrow and
technical, and an exact-term match over section chunks is both more reliable and
fully inspectable — there is no opaque similarity score to argue with, and no
model dependency in the grounding path. Scoring is TF-IDF-weighted term overlap
with a phrase bonus, computed locally.

Every retrieved passage carries its document and heading, and agents cite that
citation string. `guardrails` checks that grounded claims carry one.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from . import config as cfg

_STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "is", "are", "was", "were",
    "for", "on", "at", "by", "with", "that", "this", "it", "as", "from", "be",
    "not", "but", "than", "which", "its", "into", "per", "has", "have", "had",
    "so", "if", "then", "there", "their", "they", "them", "what", "when", "how",
}


def _tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9_]+", text.lower())
            if t not in _STOPWORDS and len(t) > 2]


@dataclass
class Passage:
    doc: str
    heading: str
    text: str

    @property
    def citation(self) -> str:
        return f"{self.doc} § {self.heading}" if self.heading else self.doc


@dataclass
class Hit:
    passage: Passage
    score: float

    def as_dict(self) -> dict:
        return {
            "citation": self.passage.citation,
            "score": round(self.score, 4),
            "excerpt": _excerpt(self.passage.text),
        }


def _excerpt(text: str, limit: int = 280) -> str:
    flat = " ".join(text.split())
    return flat if len(flat) <= limit else flat[:limit].rsplit(" ", 1)[0] + "..."


def _ascii(text: str) -> str:
    """Console-safe rendering. The Windows console is cp1252 and dies on the
    typographic characters the reports are full of."""
    return text.encode("ascii", "replace").decode("ascii")


class KnowledgeBase:
    """Section-chunked corpus of this project's own documentation."""

    def __init__(self, sources: list[Path] | None = None):
        self.passages: list[Passage] = []
        self._doc_freq: Counter = Counter()
        self._passage_tokens: list[Counter] = []

        for path in (sources or cfg.KNOWLEDGE_SOURCES):
            if not path.exists():
                continue
            self._ingest(path)

        for tokens in self._passage_tokens:
            for term in tokens:
                self._doc_freq[term] += 1
        self._n = max(1, len(self.passages))

    def _ingest(self, path: Path) -> None:
        text = path.read_text(encoding="utf-8")
        heading = ""
        buffer: list[str] = []

        def flush():
            body = "\n".join(buffer).strip()
            if len(body) > 60:
                passage = Passage(doc=path.name, heading=heading, text=body)
                self.passages.append(passage)
                self._passage_tokens.append(Counter(_tokens(heading + " " + body)))

        for line in text.splitlines():
            if line.startswith("#"):
                flush()
                buffer = []
                heading = line.lstrip("#").strip()
            else:
                buffer.append(line)
        flush()

    def search(self, query: str, top_k: int = cfg.RETRIEVAL_TOP_K) -> list[Hit]:
        """TF-IDF weighted overlap, with a bonus for multi-word phrase hits."""
        query_terms = _tokens(query)
        if not query_terms:
            return []
        wanted = Counter(query_terms)
        lowered = query.lower()

        scored: list[Hit] = []
        for passage, tokens in zip(self.passages, self._passage_tokens):
            if not tokens:
                continue
            total = sum(tokens.values())
            score = 0.0
            for term, count in wanted.items():
                if term not in tokens:
                    continue
                tf = tokens[term] / total
                idf = math.log(self._n / (1 + self._doc_freq[term])) + 1.0
                score += tf * idf * count

            # Phrase bonus: consecutive query bigrams appearing verbatim.
            body = passage.text.lower()
            for i in range(len(query_terms) - 1):
                bigram = f"{query_terms[i]} {query_terms[i + 1]}"
                if bigram in body or bigram in lowered and bigram in passage.heading.lower():
                    score += 0.02

            if score > 0:
                scored.append(Hit(passage=passage, score=score))

        scored.sort(key=lambda h: h.score, reverse=True)
        return [h for h in scored[:top_k] if h.score >= cfg.MIN_RETRIEVAL_SCORE]

    def ground(self, question: str, top_k: int = cfg.RETRIEVAL_TOP_K) -> dict:
        """Retrieve and return citations plus excerpts, for an agent to quote."""
        hits = self.search(question, top_k)
        return {
            "question": question,
            "grounded": bool(hits),
            "citations": [h.passage.citation for h in hits],
            "passages": [h.as_dict() for h in hits],
        }


_KB: KnowledgeBase | None = None


def knowledge_base() -> KnowledgeBase:
    global _KB
    if _KB is None:
        _KB = KnowledgeBase()
    return _KB


def main() -> int:
    kb = knowledge_base()
    print(f"Indexed {len(kb.passages)} passages from "
          f"{len({p.doc for p in kb.passages})} documents\n")

    probes = [
        "why are pocket parks not recommended",
        "how confident are the tree canopy numbers",
        "what is the actionable ceiling",
        "is albedo reliable for cool roof decisions",
        "why percentile instead of a threshold",
        "how was degrees Celsius derived",
    ]
    for probe in probes:
        result = kb.ground(probe)
        print(f"Q: {probe}")
        if not result["grounded"]:
            print("   NOT GROUNDED — no passage passed the score floor\n")
            continue
        for passage in result["passages"]:
            print(f"   [{passage['score']:.3f}] {_ascii(passage['citation'])}")
            print(f"           {_ascii(passage['excerpt'][:150])}")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
