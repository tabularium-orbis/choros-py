"""Offline country, currency and subdivision lookups from a pinned Choros data export."""

from importlib import import_module

from . import country, currency
from ._generated import DATA_VERSION
from ._models import Coordinates, Country, Currency, Subdivision

# Type checkers treat this name as true. Importing it from typing would slow the import.
TYPE_CHECKING = False
if TYPE_CHECKING:
    from . import subdivision

__all__ = [
    "DATA_VERSION",
    "Coordinates",
    "Country",
    "Currency",
    "Subdivision",
    "country",
    "currency",
    "subdivision",
]


def __getattr__(name: str) -> object:
    # Subdivisions are the largest table, so they load on first use.
    if name == "subdivision":
        return import_module(".subdivision", __name__)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
