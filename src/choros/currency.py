"""Currency records from ISO 4217 and lookups.

Lookups ignore surrounding space and ASCII letter case.
"""

from ._generated import CURRENCIES
from ._models import Currency, code_key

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


__all__ = ["Currency", "all", "by_code", "by_numeric"]
