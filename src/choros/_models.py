"""Immutable records exposed by the Choros catalogs."""

from dataclasses import dataclass


def ascii_upper(code: str) -> str:
    """Uppercase a code, leaving non-ASCII input unchanged so it matches nothing.

    ``str.upper`` maps some other letters to ASCII, such as "ß" to "SS".
    """
    return code.upper() if code.isascii() else code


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


@dataclass(frozen=True, slots=True)
class Currency:
    """A currency record from ISO 4217."""

    code: str
    numeric: str
    name: str


@dataclass(frozen=True, slots=True)
class Subdivision:
    """An administrative subdivision from ISO 3166-2."""

    code: str
    country: str
    name: str
    category: str
    parent: str | None
