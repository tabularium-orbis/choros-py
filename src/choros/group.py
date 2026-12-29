"""Geopolitical, economic, customs, military, and regional country groupings."""

from __future__ import annotations

from . import country
from ._generated_groups import GROUPS
from ._models import Country, Group
from ._text import code_key

_BY_CODE: dict[str, Group] = {g.code: g for g in GROUPS}
_BY_COUNTRY_LISTS: dict[str, list[Group]] = {}
for _grp in GROUPS:
    for _cc in _grp.members:
        _BY_COUNTRY_LISTS.setdefault(_cc, []).append(_grp)
_BY_COUNTRY: dict[str, tuple[Group, ...]] = {
    _cc: tuple(_items) for _cc, _items in _BY_COUNTRY_LISTS.items()
}
del _BY_COUNTRY_LISTS


def all() -> tuple[Group, ...]:
    """Return all country groupings sorted by code."""
    return GROUPS


def by_code(code: str) -> Group | None:
    """Find a country grouping by code, ignoring surrounding space and ASCII case."""
    return _BY_CODE.get(code_key(code))


def members(code: str) -> tuple[str, ...]:
    """Return the sorted ISO 3166-1 alpha-2 member codes of a grouping."""
    grp = by_code(code)
    return grp.members if grp is not None else ()


def member_countries(code: str) -> tuple[Country, ...]:
    """Return full :class:`Country` records for all members of a grouping."""
    out: list[Country] = []
    for cc in members(code):
        rec = country.by_alpha2(cc)
        if rec is not None:
            out.append(rec)
    return tuple(out)


def is_member(country_code: str, code: str) -> bool:
    """Report whether ``country_code`` belongs to the grouping ``code``."""
    grp = by_code(code)
    if grp is None:
        return False
    return code_key(country_code) in grp.members


def by_country(country_code: str) -> tuple[Group, ...]:
    """Return all groupings to which ``country_code`` belongs, sorted by code."""
    return _BY_COUNTRY.get(code_key(country_code), ())


def by_category(category: str) -> tuple[Group, ...]:
    """Return all groupings matching ``category`` (case-insensitive), sorted by code."""
    trimmed = category.strip()
    if not trimmed or not trimmed.isascii():
        return ()
    lower = trimmed.lower()
    return tuple(g for g in GROUPS if g.category == lower)


__all__ = [
    "Group",
    "all",
    "by_category",
    "by_code",
    "by_country",
    "is_member",
    "member_countries",
    "members",
]
