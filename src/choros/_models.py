"""Immutable records exposed by the Choros catalogs."""

import datetime
import math
import zoneinfo
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Coordinates:
    """A position in decimal degrees."""

    latitude: float
    """Degrees north of the equator; negative values are south."""
    longitude: float
    """Degrees east of Greenwich; negative values are west."""

    def distance_km(self, other: "Coordinates") -> float:
        """Great-circle distance in kilometers using the WGS-84 Haversine formula."""
        earth_radius_km = 6371.0088
        lat1 = math.radians(self.latitude)
        lat2 = math.radians(other.latitude)
        dlat = math.radians(other.latitude - self.latitude)
        dlon = math.radians(other.longitude - self.longitude)
        sin_dlat = math.sin(dlat / 2.0)
        sin_dlon = math.sin(dlon / 2.0)
        a = min(1.0, sin_dlat * sin_dlat + math.cos(lat1) * math.cos(lat2) * sin_dlon * sin_dlon)
        return 2.0 * earth_radius_km * math.asin(math.sqrt(a))


@dataclass(frozen=True, slots=True)
class Country:
    """A country record from ISO 3166-1, or Kosovo under its user-assigned code ``XK``.

    ``numeric`` is empty for Kosovo, which has no ISO numeric code.
    """

    alpha2: str
    alpha3: str
    numeric: str
    name: str
    official_name: str | None
    flag: str
    aliases: tuple[str, ...]
    """Other names in common use, such as ``Czech Republic``."""
    demonym: str | None
    capital: str | None
    coordinates: Coordinates | None
    """Position of the country's primary time zone city (for Brazil it is São Paulo;
    for Australia, Sydney; for Russia, Moscow).

    ``None`` for the uninhabited Bouvet Island and Heard Island and McDonald Islands,
    which have no time zone.
    """
    region: str
    """UN M49 region code, such as ``019``."""
    region_name: str
    subregion: str
    """UN M49 subregion code, such as ``005``."""
    subregion_name: str
    currencies: tuple[str, ...]
    """ISO 4217 codes of the currencies in use."""
    languages: tuple[str, ...]
    """Language codes, such as ``pt``."""
    calling_codes: tuple[str, ...]
    """International calling codes without the plus sign, such as ``55``."""
    tld: str | None
    """Country-code top-level domain, such as ``.br``."""
    ioc: str | None
    """International Olympic Committee code."""
    fifa: str | None
    vehicle_code: str | None
    """International vehicle registration code."""
    independent: bool
    """Whether the country is independent, rather than a dependent territory."""
    user_assigned: bool
    """Whether the code is user-assigned instead of part of ISO 3166-1."""


@dataclass(frozen=True, slots=True)
class Currency:
    """A currency record from ISO 4217."""

    code: str
    numeric: str
    name: str
    symbol: str | None
    """Symbol, such as ``R$``, when there is one."""
    minor_units: int
    """Number of decimal places.

    Follows Unicode CLDR where available, which can differ from ISO 4217.
    """
    countries: tuple[str, ...]
    """Two-letter codes of the countries that use the currency."""


@dataclass(frozen=True, slots=True)
class Subdivision:
    """An administrative subdivision from ISO 3166-2."""

    code: str
    country: str
    name: str
    category: str
    parent: str | None


@dataclass(frozen=True, slots=True)
class HolidaySource:
    """An official source document referenced by a holiday calendar."""

    country: str
    url: str
    published: str | None


@dataclass(frozen=True, slots=True)
class Holiday:
    """A holiday entry on a civil date."""

    date: datetime.date
    name: str
    english_name: str
    country: str
    subdivision: str | None
    type: str
    observed: bool
    note: str | None
    source: str
    status: str


@dataclass(frozen=True, slots=True)
class Zone:
    """A canonical IANA Time Zone Database entry from ``zone1970.tab``."""

    id: str
    countries: tuple[str, ...]
    coordinates: Coordinates
    comment: str | None
    aliases: tuple[str, ...]
    windows: str | None

    def to_zoneinfo(self) -> zoneinfo.ZoneInfo:
        """Return the standard library :class:`zoneinfo.ZoneInfo` for this zone.

        Requires system IANA time zone data or the ``tzdata`` package (notably on Windows).
        """
        return zoneinfo.ZoneInfo(self.id)
