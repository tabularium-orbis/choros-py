"""Offline country and currency lookups from Choros's pinned ISO data."""

from ._generated import COUNTRIES, CURRENCIES
from ._models import Country, Currency, ascii_upper

_BY_ALPHA2 = {country.alpha2: country for country in COUNTRIES}
_BY_ALPHA3 = {country.alpha3: country for country in COUNTRIES}
_BY_COUNTRY_NUMERIC = {country.numeric: country for country in COUNTRIES}
_BY_CURRENCY_CODE = {currency.code: currency for currency in CURRENCIES}
_BY_CURRENCY_NUMERIC = {currency.numeric: currency for currency in CURRENCIES}


def countries() -> tuple[Country, ...]:
    """Return all country records in the source order."""
    return COUNTRIES


def currencies() -> tuple[Currency, ...]:
    """Return all currency records in the source order."""
    return CURRENCIES


def by_alpha2(code: str) -> Country | None:
    """Find a country by its two-letter code, ignoring ASCII letter case."""
    return _BY_ALPHA2.get(ascii_upper(code))


def by_alpha3(code: str) -> Country | None:
    """Find a country by its three-letter code, ignoring ASCII letter case."""
    return _BY_ALPHA3.get(ascii_upper(code))


def by_country_numeric(code: str) -> Country | None:
    """Find a country by its exact three-digit numeric code."""
    return _BY_COUNTRY_NUMERIC.get(code)


def by_currency_code(code: str) -> Currency | None:
    """Find a currency by its three-letter code, ignoring ASCII letter case."""
    return _BY_CURRENCY_CODE.get(ascii_upper(code))


def by_currency_numeric(code: str) -> Currency | None:
    """Find a currency by its exact three-digit numeric code."""
    return _BY_CURRENCY_NUMERIC.get(code)


__all__ = [
    "Country",
    "Currency",
    "by_alpha2",
    "by_alpha3",
    "by_country_numeric",
    "by_currency_code",
    "by_currency_numeric",
    "countries",
    "currencies",
]
