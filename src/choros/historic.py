"""ISO 3166-3 formerly used country codes."""

from __future__ import annotations

from ._generated_historic import BY_CODE, BY_FORMER_ALPHA2, BY_SUCCESSOR, HISTORIC_COUNTRIES
from ._models import HistoricCountry
from ._text import code_key


def all() -> tuple[HistoricCountry, ...]:
    """Return all ISO 3166-3 historic countries, sorted by code."""
    return HISTORIC_COUNTRIES


def by_code(code: str) -> HistoricCountry | None:
    """Find a historic country by its 4-letter ISO 3166-3 code."""
    return BY_CODE.get(code_key(code))


def by_former_alpha2(alpha2: str) -> tuple[HistoricCountry, ...]:
    """Return all historic countries that formerly held ``alpha2``, sorted by code."""
    return BY_FORMER_ALPHA2.get(code_key(alpha2), ())


def by_successor(alpha2: str) -> tuple[HistoricCountry, ...]:
    """Return all historic countries that transitioned into ``alpha2``, sorted by code."""
    return BY_SUCCESSOR.get(code_key(alpha2), ())


__all__ = ["all", "by_code", "by_former_alpha2", "by_successor"]
