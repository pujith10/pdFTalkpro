from __future__ import annotations

from collections import defaultdict


COMPARE_TERMS = {"compare", "difference", "different", "vs", "versus"}


def is_compare_query(query: str) -> bool:
    lowered = query.lower()
    return any(term in lowered for term in COMPARE_TERMS)


def compare_sources(sources: list[dict]) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for source in sources:
        grouped[source.get("source", "Unknown")].append(source)
    return dict(grouped)
