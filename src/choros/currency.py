"""Currency records from ISO 4217 and lookups.

Lookups ignore surrounding space and letter case. Name lookups also ignore Latin
diacritics.
"""

from functools import cache

from ._generated import CURRENCIES
from ._models import Currency
from ._text import code_key, name_key

_BY_CODE = {currency.code: currency for currency in CURRENCIES}
_BY_NUMERIC = {currency.numeric: currency for currency in CURRENCIES}


def all() -> tuple[Currency, ...]:
    """Return all currencies, sorted by code."""
    return CURRENCIES


def by_code(code: str) -> Currency | None:
    """Find a currency by its three-letter code."""
    return _BY_CODE.get(code_key(code))


def by_numeric(code: str) -> Currency | None:
    """Find a currency by its three-digit numeric code, including leading zeroes."""
    return _BY_NUMERIC.get(code.strip())


@cache
def _by_name() -> dict[str, Currency]:
    # A currency that a country uses comes last, so it wins a shared name.
    ordered = sorted(CURRENCIES, key=lambda currency: bool(currency.countries))
    return {name_key(currency.name): currency for currency in ordered}


def by_name(name: str) -> Currency | None:
    """Find a currency by its name, ignoring case and diacritics.

    When currencies share a name, the one that a country uses is found:
    ``Bolívar Soberano`` is ``VES``, not ``VED``.
    """
    return _by_name().get(name_key(name))


__all__ = ["Currency", "all", "by_code", "by_name", "by_numeric"]
