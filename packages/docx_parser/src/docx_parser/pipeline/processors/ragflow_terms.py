from __future__ import annotations

from typing import Any

TERM_ALIASES: dict[str, list[str]] = {
    "FRP": ["玻璃钢", "玻璃纤维增强塑料"],
    "特氟龙": ["PTFE", "聚四氟乙烯"],
    "SUS304": ["304不锈钢"],
    "千分之三": ["3‰", "0.3%", "0.003"],
    "玻纤布": ["玻璃纤维布", "玻璃纤维纱布"],
}


def find_term_aliases(text: str) -> list[dict[str, Any]]:
    """Return whitelist aliases whose canonical term or alias appears in text."""

    normalized = text.lower()
    matched: list[dict[str, Any]] = []
    for term, aliases in TERM_ALIASES.items():
        values = [term, *aliases]
        if any(value.lower() in normalized for value in values):
            matched.append({"term": term, "aliases": aliases, "source": "whitelist"})
    return matched
