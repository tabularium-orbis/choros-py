"""Offline country, currency, subdivision, holiday, timezone, and name lookups from Choros data."""

from importlib import import_module

from . import country, currency
from ._generated import DATA_VERSION
from ._models import (
    Coordinates,
    Country,
    CountryLanguage,
    Currency,
    Group,
    Holiday,
    HolidaySource,
    Language,
    Script,
    Subdivision,
    Tag,
    WeightedTag,
    Zone,
)

# Type checkers treat this name as true. Importing it from typing would slow the import.
TYPE_CHECKING = False
if TYPE_CHECKING:
    from . import group, holidays, locale, names, search, subdivision, timezone

__all__ = [
    "DATA_VERSION",
    "Coordinates",
    "Country",
    "CountryLanguage",
    "Currency",
    "Group",
    "Holiday",
    "HolidaySource",
    "Language",
    "Script",
    "Subdivision",
    "Tag",
    "WeightedTag",
    "Zone",
    "country",
    "currency",
    "group",
    "holidays",
    "locale",
    "names",
    "search",
    "subdivision",
    "timezone",
]


def __getattr__(name: str) -> object:
    # Larger catalogs load on first use so `import choros` stays lightweight.
    if name in ("group", "holidays", "locale", "names", "search", "subdivision", "timezone"):
        return import_module(f".{name}", __name__)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
