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

    def distance_miles(self, other: "Coordinates") -> float:
        """Great-circle distance in statute miles."""
        return self.distance_km(other) * 0.621371192237334

    def bearing(self, other: "Coordinates") -> float:
        """Initial compass bearing in degrees ``[0, 360)`` from ``self`` to ``other``."""
        lat1 = math.radians(self.latitude)
        lat2 = math.radians(other.latitude)
        dlon = math.radians(other.longitude - self.longitude)
        y = math.sin(dlon) * math.cos(lat2)
        x = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
        return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0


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
class MakeupWorkday:
    """A weekend date that the publisher turned into a working day."""

    date: datetime.date
    country: str
    subdivision: str | None
    note: str | None
    """The publisher's wording in the source language, such as the day off it makes up for."""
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


@dataclass(frozen=True, slots=True)
class Group:
    """A geopolitical, economic, customs, military, or regional country grouping."""

    code: str
    name: str
    category: str
    members: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class CountryLanguage:
    """Speaker share and official status of a language within a country."""

    language: str
    population_percent: float
    status: str = ""


@dataclass(frozen=True, slots=True)
class Language:
    """An ISO 639-1/2/3 language record."""

    code: str
    alpha2: str | None
    alpha3: str | None
    name: str
    scope: str | None
    type: str | None
    countries: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Script:
    """An ISO 15924 writing script record."""

    code: str
    numeric: str
    name: str
    direction: str

    @property
    def is_rtl(self) -> bool:
        """Return whether the script is written right-to-left."""
        return self.direction == "RTL"


@dataclass(frozen=True, slots=True)
class Tag:
    """A parsed BCP 47 language tag (e.g. ``pt-Latn-BR`` or ``es-419``)."""

    language: str = ""
    script: str | None = None
    region: str | None = None
    region_m49: str | None = None
    variants: tuple[str, ...] = ()

    def __str__(self) -> str:
        parts: list[str] = []
        if self.language:
            parts.append(self.language.lower() if self.language.isascii() else self.language)
        if self.script:
            sc = self.script
            if len(sc) == 4 and sc.isascii():
                sc = sc[0].upper() + sc[1:].lower()
            parts.append(sc)
        if self.region:
            parts.append(self.region.upper() if self.region.isascii() else self.region)
        elif self.region_m49:
            parts.append(self.region_m49)
        for v in self.variants:
            if v:
                parts.append(v.lower() if v.isascii() else v)
        return "-".join(parts)

    def is_valid(self) -> bool:
        from . import locale

        return locale._tag_is_valid(self)

    def maximize(self) -> "Tag":
        from . import locale

        return locale._tag_maximize(self)

    def minimize(self) -> "Tag":
        from . import locale

        return locale._tag_minimize(self)

    def script_direction(self) -> str:
        from . import locale

        return locale._tag_script_direction(self)

    @property
    def is_rtl(self) -> bool:
        return self.script_direction() == "RTL"


@dataclass(frozen=True, slots=True)
class WeightedTag:
    """A weighted entry parsed from an HTTP ``Accept-Language`` header."""

    tag: Tag | None
    quality: float
    wildcard: bool = False


@dataclass(frozen=True, slots=True)
class HistoricCountry:
    """An ISO 3166-3 formerly used country entry."""

    code: str
    alpha2: str
    alpha3: str
    numeric: str
    name: str
    withdrawn: str | None
    successors: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Preferences:
    """Unicode CLDR regional defaults for a country or territory."""

    country: str
    preferred_language: str | None
    measurement_system: str
    temperature_unit: str
    paper_size: str
    currency_pattern: str
    decimal_separator: str
    group_separator: str
    hour_cycle: str
    date_order: str
    date_format: str
    calendar: str
    numbering_system: str
    first_day_of_week: str
    weekend_start: str
    weekend_end: str


@dataclass(frozen=True, slots=True)
class TravelInfo:
    """Travel, emergency, and electrical standards for a country or territory."""

    country: str
    driving_side: str | None
    voltage: int
    frequency: int
    plug_types: tuple[str, ...]
    emergency_numbers: tuple[str, ...]
    emergency_pattern: str


@dataclass(frozen=True, slots=True)
class ElectricalSupply:
    """A nominal household electrical supply in volts and hertz."""

    voltage: int
    frequency: int


@dataclass(frozen=True, slots=True)
class PlugVariant:
    """One household plug configuration within a plug family."""

    pins: int
    grounded: bool
    rated_amps: float


@dataclass(frozen=True, slots=True)
class PlugInfo:
    """A plug family specification and selected common household variants."""

    type: str
    description: str
    variants: tuple[PlugVariant, ...]


@dataclass(frozen=True, slots=True)
class SocketInfo:
    """Common physical fits for a socket family."""

    type: str
    accepts: tuple[str, ...]
    variant_dependent: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class PlugUsage:
    """Evidence entry for one plug family in a country's travel profile."""

    type: str
    status: str
    standard: str | None
    scope: str | None
    authority: str | None
    source: str | None
    verified_on: str | None


@dataclass(frozen=True, slots=True)
class PhoneMetadata:
    """Country-level dialing rules and validation metadata from ``libphonenumber``."""

    country: str
    calling_code: str
    main_country: bool
    international_prefix: str | None
    national_prefix: str | None
    leading_digits: str | None
    national_pattern: str
    national_lengths: tuple[int, ...]
    example_number: str | None


@dataclass(frozen=True, slots=True)
class PhoneNumber:
    """A validated, parsed ITU-T E.164 telephone number."""

    country: str
    calling_code: str
    national: str
    e164: str
    type: str = ""

    def __str__(self) -> str:
        return self.e164

    def format_national(self) -> str:
        """Format this number using its country's domestic numbering format."""
        from . import phone

        formatted = phone.format_national(self.country, self.national)
        return formatted if formatted is not None else self.national

    def format_international(self) -> str:
        """Format this number using its country's international display format."""
        from . import phone

        formatted = phone.format_international(self.country, self.national)
        return formatted if formatted is not None else self.e164

    def rfc3966(self, extension: str = "") -> str | None:
        """Format this number as an RFC 3966 global ``tel:`` URI."""
        from . import phone

        return phone.format_rfc3966(self.e164, extension)


@dataclass(frozen=True, slots=True)
class AddressFormat:
    """Country-level postal address rules and field metadata from ``libaddressinput``."""

    country: str
    template: str
    latin_template: str | None
    required: tuple[str, ...]
    uppercase: tuple[str, ...]
    postal_code_pattern: str | None
    postal_code_example: str | None
    postal_code_type: str | None
    state_type: str | None
    locality_type: str | None
    sublocality_type: str | None


@dataclass(frozen=True, slots=True)
class AddressSubdivisionFormat:
    """Subdivision-level postal metadata from ``libaddressinput``."""

    country: str
    key: str
    code: str | None
    name: str | None
    latin_name: str | None
    postal_code_pattern: str | None
    postal_code_example: str | None


@dataclass(frozen=True, slots=True)
class AddressInput:
    """Structured address fields for :func:`choros.address.render` and
    :func:`choros.address.validate`.
    """

    name: str = ""
    organization: str = ""
    street_lines: tuple[str, ...] = ()
    dependent_locality: str = ""
    city: str = ""
    state: str = ""
    postal_code: str = ""
    sorting_code: str = ""


@dataclass(frozen=True, slots=True)
class AddressIssue:
    """A validation problem reported by :func:`choros.address.validate`."""

    field: str | None
    code: str
