"""ISO 3166-2 country subdivision records and lookups."""

from __future__ import annotations

import unicodedata

from ._generated import SUBDIVISIONS
from ._models import Subdivision, ascii_upper

_BY_CODE = {subdivision.code: subdivision for subdivision in SUBDIVISIONS}
_BY_COUNTRY: dict[str, tuple[Subdivision, ...]] = {}
_BY_PARENT: dict[str, tuple[Subdivision, ...]] = {}

for _subdivision in SUBDIVISIONS:
    _BY_COUNTRY.setdefault(_subdivision.country, ())
    _BY_COUNTRY[_subdivision.country] += (_subdivision,)
    if _subdivision.parent is not None:
        _BY_PARENT.setdefault(_subdivision.parent, ())
        _BY_PARENT[_subdivision.parent] += (_subdivision,)


def _code_key(value: str) -> str:
    return ascii_upper(value.strip())


# Letters and apostrophes that NFKD leaves as they are.
_PLAIN = str.maketrans(
    {
        "æ": "ae",
        "ð": "d",
        "ø": "o",
        "þ": "th",
        "đ": "d",
        "ħ": "h",
        "ı": "i",
        "ĸ": "k",
        "ŀ": "l",
        "ł": "l",
        "ŉ": "n",
        "ŋ": "n",
        "œ": "oe",
        "ŧ": "t",
        "\u2018": "'",
        "\u2019": "'",
        "\u02bc": "'",
    }
)


def _name_key(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value.casefold().strip()).translate(_PLAIN)
    return "".join(char for char in normalized if not unicodedata.combining(char))


def country_for_code(code: str) -> str | None:
    """Return the alpha-2 country prefix for a recognized subdivision code."""
    record = _BY_CODE.get(_code_key(code))
    return record.country if record is not None else None


def by_code(code: str) -> Subdivision | None:
    """Find a subdivision by ISO 3166-2 code, ignoring surrounding space and case."""
    return _BY_CODE.get(_code_key(code))


def by_country(country: str) -> tuple[Subdivision, ...]:
    """Return all subdivisions for a country, sorted by code."""
    return _BY_COUNTRY.get(_code_key(country), ())


def by_name(country: str, name: str) -> Subdivision | None:
    """Find a subdivision by name, ignoring case and diacritics.

    Exact names take precedence over bracketed alternate names and leading names
    before comma qualifiers, matching the Go package's lookup behavior.
    """
    key = _name_key(name)
    if not key:
        return None
    subdivisions = by_country(country)

    for subdivision in subdivisions:
        if _name_key(subdivision.name) == key:
            return subdivision

    for subdivision in subdivisions:
        before, separator, rest = subdivision.name.partition("[")
        if separator:
            if _name_key(before) == key:
                return subdivision
            alternate, closing, _ = rest.partition("]")
            if closing and _name_key(alternate) == key:
                return subdivision
        before_comma, comma, _ = subdivision.name.partition(",")
        if comma and _name_key(before_comma) == key:
            return subdivision
    return None


def top_level(country: str) -> tuple[Subdivision, ...]:
    """Return top-level subdivisions with no parent for a country."""
    return tuple(subdivision for subdivision in by_country(country) if subdivision.parent is None)


def children(parent: str) -> tuple[Subdivision, ...]:
    """Return direct child subdivisions of an ISO 3166-2 code."""
    return _BY_PARENT.get(_code_key(parent), ())


def by_category(country: str, category: str) -> tuple[Subdivision, ...]:
    """Return subdivisions whose category matches case-insensitively."""
    key = category.strip().casefold()
    if not key:
        return ()
    return tuple(
        subdivision for subdivision in by_country(country) if subdivision.category.casefold() == key
    )


def all_subdivisions() -> tuple[Subdivision, ...]:
    """Return all ISO 3166-2 subdivision records, sorted by code."""
    return SUBDIVISIONS


__all__ = [
    "Subdivision",
    "all_subdivisions",
    "by_category",
    "by_code",
    "by_country",
    "by_name",
    "children",
    "country_for_code",
    "top_level",
]
