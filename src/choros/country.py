"""Country records from ISO 3166-1, plus Kosovo, and lookups.

Lookups ignore surrounding space and ASCII letter case.
"""

from ._generated import COUNTRIES
from ._models import Country, code_key

_BY_ALPHA2 = {country.alpha2: country for country in COUNTRIES}
_BY_ALPHA3 = {country.alpha3: country for country in COUNTRIES}
_BY_NUMERIC = {country.numeric: country for country in COUNTRIES if country.numeric}


def all() -> tuple[Country, ...]:
    """Return all countries, sorted by two-letter code."""
    return COUNTRIES


def by_alpha2(code: str) -> Country | None:
    """Find a country by its two-letter code."""
    return _BY_ALPHA2.get(code_key(code))


def by_alpha3(code: str) -> Country | None:
    """Find a country by its three-letter code."""
    return _BY_ALPHA3.get(code_key(code))


def by_numeric(code: str) -> Country | None:
    """Find a country by its three-digit numeric code, including leading zeroes."""
    return _BY_NUMERIC.get(code.strip())


__all__ = ["Country", "all", "by_alpha2", "by_alpha3", "by_numeric"]
