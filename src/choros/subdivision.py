"""ISO 3166-2 country subdivision records and lookups."""

from __future__ import annotations

from ._generated_subdivisions import SUBDIVISIONS
from ._models import Subdivision
from ._text import code_key, name_key

_BY_CODE = {subdivision.code: subdivision for subdivision in SUBDIVISIONS}
_by_country_lists: dict[str, list[Subdivision]] = {}
_by_parent_lists: dict[str, list[Subdivision]] = {}

for _subdivision in SUBDIVISIONS:
    _by_country_lists.setdefault(_subdivision.country, []).append(_subdivision)
    if _subdivision.parent is not None:
        _by_parent_lists.setdefault(_subdivision.parent, []).append(_subdivision)

_BY_COUNTRY: dict[str, tuple[Subdivision, ...]] = {
    code: tuple(items) for code, items in _by_country_lists.items()
}
_BY_PARENT: dict[str, tuple[Subdivision, ...]] = {
    code: tuple(items) for code, items in _by_parent_lists.items()
}
del _by_country_lists, _by_parent_lists, _subdivision


def country_for_code(code: str) -> str | None:
    """Return the alpha-2 country prefix for a recognized subdivision code."""
    record = _BY_CODE.get(code_key(code))
    return record.country if record is not None else None


def by_code(code: str) -> Subdivision | None:
    """Find a subdivision by ISO 3166-2 code, ignoring surrounding space and case."""
    return _BY_CODE.get(code_key(code))


def by_country(country: str) -> tuple[Subdivision, ...]:
    """Return all subdivisions for a country, sorted by code."""
    return _BY_COUNTRY.get(code_key(country), ())


def by_name(country: str, name: str) -> Subdivision | None:
    """Find a subdivision by name, ignoring case and diacritics.

    Exact names take precedence over bracketed alternate names and leading names
    before comma qualifiers, matching the Go package's lookup behavior.
    """
    key = name_key(name)
    if not key:
        return None
    subdivisions = by_country(country)

    for subdivision in subdivisions:
        if name_key(subdivision.name) == key:
            return subdivision

    for subdivision in subdivisions:
        before, separator, rest = subdivision.name.partition("[")
        if separator:
            if name_key(before) == key:
                return subdivision
            alternate, closing, _ = rest.partition("]")
            if closing and name_key(alternate) == key:
                return subdivision
        before_comma, comma, _ = subdivision.name.partition(",")
        if comma and name_key(before_comma) == key:
            return subdivision
    return None


def top_level(country: str) -> tuple[Subdivision, ...]:
    """Return top-level subdivisions with no parent for a country."""
    return tuple(subdivision for subdivision in by_country(country) if subdivision.parent is None)


def children(parent: str) -> tuple[Subdivision, ...]:
    """Return direct child subdivisions of an ISO 3166-2 code."""
    return _BY_PARENT.get(code_key(parent), ())


def by_category(country: str, category: str) -> tuple[Subdivision, ...]:
    """Return subdivisions whose category matches case-insensitively."""
    key = category.strip().casefold()
    if not key:
        return ()
    return tuple(
        subdivision for subdivision in by_country(country) if subdivision.category.casefold() == key
    )


def all() -> tuple[Subdivision, ...]:
    """Return all ISO 3166-2 subdivision records, sorted by code."""
    return SUBDIVISIONS


__all__ = [
    "Subdivision",
    "all",
    "by_category",
    "by_code",
    "by_country",
    "by_name",
    "children",
    "country_for_code",
    "top_level",
]
