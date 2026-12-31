"""Offline country, currency, subdivision, holiday, timezone, locale, geo, historic,
preferences, travel, phone, address, and name lookups from Choros data.
"""

from importlib import import_module

from . import country, currency
from ._generated import DATA_VERSION
from ._models import (
    AddressFormat,
    AddressInput,
    AddressIssue,
    AddressSubdivisionFormat,
    Coordinates,
    Country,
    CountryLanguage,
    Currency,
    ElectricalSupply,
    Group,
    HistoricCountry,
    Holiday,
    HolidaySource,
    Language,
    MakeupWorkday,
    PhoneMetadata,
    PhoneNumber,
    PlugInfo,
    PlugUsage,
    PlugVariant,
    Preferences,
    Script,
    SocketInfo,
    Subdivision,
    Tag,
    TravelInfo,
    WeightedTag,
    Zone,
)

# Type checkers treat this name as true. Importing it from typing would slow the import.
TYPE_CHECKING = False
if TYPE_CHECKING:
    from . import (
        address,
        geo,
        group,
        historic,
        holidays,
        locale,
        names,
        phone,
        preferences,
        search,
        subdivision,
        timezone,
        travel,
    )

__all__ = [
    "DATA_VERSION",
    "AddressFormat",
    "AddressInput",
    "AddressIssue",
    "AddressSubdivisionFormat",
    "Coordinates",
    "Country",
    "CountryLanguage",
    "Currency",
    "ElectricalSupply",
    "Group",
    "HistoricCountry",
    "Holiday",
    "HolidaySource",
    "Language",
    "MakeupWorkday",
    "PhoneMetadata",
    "PhoneNumber",
    "PlugInfo",
    "PlugUsage",
    "PlugVariant",
    "Preferences",
    "Script",
    "SocketInfo",
    "Subdivision",
    "Tag",
    "TravelInfo",
    "WeightedTag",
    "Zone",
    "address",
    "country",
    "currency",
    "geo",
    "group",
    "historic",
    "holidays",
    "locale",
    "names",
    "phone",
    "preferences",
    "search",
    "subdivision",
    "timezone",
    "travel",
]


def __getattr__(name: str) -> object:
    # Larger catalogs load on first use so `import choros` stays lightweight.
    if name in (
        "address",
        "geo",
        "group",
        "historic",
        "holidays",
        "locale",
        "names",
        "phone",
        "preferences",
        "search",
        "subdivision",
        "timezone",
        "travel",
    ):
        return import_module(f".{name}", __name__)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
