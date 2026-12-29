"""Immutable records exposed by the Choros catalogs."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Coordinates:
    """A position in decimal degrees."""

    latitude: float
    """Degrees north of the equator; negative values are south."""
    longitude: float
    """Degrees east of Greenwich; negative values are west."""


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
    """A reference position: usually the city of the first IANA time zone listed for it.

    It is not the country's centre and can be far from the capital: for Brazil it is
    the island of Fernando de Noronha. ``None`` for the uninhabited Bouvet Island and
    Heard Island and McDonald Islands, which have no time zone.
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
