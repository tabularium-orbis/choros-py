"""Offline country, currency, subdivision and holiday lookups from a pinned Choros data export."""

from importlib import import_module

from . import country, currency
from ._generated import DATA_VERSION
from ._models import Coordinates, Country, Currency, Holiday, HolidaySource, Subdivision

# Type checkers treat this name as true. Importing it from typing would slow the import.
TYPE_CHECKING = False
if TYPE_CHECKING:
    from . import holidays, subdivision

__all__ = [
    "DATA_VERSION",
    "Coordinates",
    "Country",
    "Currency",
    "Holiday",
    "HolidaySource",
    "Subdivision",
    "country",
    "currency",
    "holidays",
    "subdivision",
]


def __getattr__(name: str) -> object:
    # Subdivisions and holidays are the largest tables, so they load on first use.
    if name in ("holidays", "subdivision"):
        return import_module(f".{name}", __name__)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
