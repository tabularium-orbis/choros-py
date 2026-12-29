"""Offline IANA Time Zone Database catalog, legacy aliases, and CLDR Windows mappings."""

from __future__ import annotations

import math

from ._generated_timezones import WINDOWS_ZONES, ZONES
from ._models import Coordinates, Zone

__all__ = [
    "Zone",
    "aliases",
    "all",
    "by_country",
    "by_id",
    "canonical",
    "countries_for",
    "from_windows",
    "is_alias",
    "is_valid",
    "nearest",
    "resolve",
    "to_windows",
]


def _ascii_upper(value: str) -> str | None:
    trimmed = value.strip()
    if not trimmed or not trimmed.isascii():
        return None
    return trimmed.upper()


_BY_ID: dict[str, Zone] = {}
_BY_ALIAS: dict[str, Zone] = {}
_BY_COUNTRY_LISTS: dict[str, list[Zone]] = {}

for _zone in ZONES:
    _BY_ID[_zone.id.upper()] = _zone
    for _alias in _zone.aliases:
        _BY_ALIAS[_alias.upper()] = _zone
    for _cc in _zone.countries:
        _BY_COUNTRY_LISTS.setdefault(_cc, []).append(_zone)

_BY_COUNTRY: dict[str, tuple[Zone, ...]] = {
    _cc: tuple(_items) for _cc, _items in _BY_COUNTRY_LISTS.items()
}
del _BY_COUNTRY_LISTS

_BY_WINDOWS: dict[str, tuple[str, dict[str, str]]] = {
    _name.upper(): (_default, _territories) for _name, _default, _territories in WINDOWS_ZONES
}


def all() -> tuple[Zone, ...]:
    """Return all canonical IANA timezones in ``zone1970.tab`` order."""
    return ZONES


def is_valid(zone_id: str) -> bool:
    """Report whether ``zone_id`` is an exact canonical IANA ID or ``UTC``/``Etc/UTC``."""
    if zone_id in ("UTC", "Etc/UTC"):
        return True
    zone = by_id(zone_id)
    return zone is not None and zone.id == zone_id


def by_id(zone_id: str) -> Zone | None:
    """Find a canonical IANA timezone by ID, ignoring surrounding space and ASCII case."""
    key = _ascii_upper(zone_id)
    if key is None:
        return None
    return _BY_ID.get(key)


def canonical(zone_id: str) -> str | None:
    """Resolve a canonical IANA ID or legacy IANA ``backward`` alias to its canonical ID."""
    zone = resolve(zone_id)
    return zone.id if zone is not None else None


def resolve(zone_id: str) -> Zone | None:
    """Find a timezone by canonical IANA ID or legacy IANA ``backward`` alias."""
    key = _ascii_upper(zone_id)
    if key is None:
        return None
    zone = _BY_ID.get(key)
    if zone is not None:
        return zone
    return _BY_ALIAS.get(key)


def is_alias(zone_id: str) -> bool:
    """Report whether ``zone_id`` is a legacy IANA ``backward`` alias (not a canonical ID)."""
    key = _ascii_upper(zone_id)
    if key is None:
        return False
    return key in _BY_ALIAS


def aliases(zone_id: str) -> tuple[str, ...]:
    """Return all legacy IANA ``backward`` aliases mapping to the given canonical zone ID."""
    zone = by_id(zone_id)
    return zone.aliases if zone is not None else ()


def countries_for(zone_id: str) -> tuple[str, ...]:
    """Return the ISO 3166-1 alpha-2 country codes overlapping the given canonical zone ID."""
    zone = by_id(zone_id)
    return zone.countries if zone is not None else ()


def by_country(country: str) -> tuple[Zone, ...]:
    """Return all canonical IANA timezones overlapping ``country`` in ``zone1970.tab`` order."""
    key = _ascii_upper(country)
    if key is None:
        return ()
    return _BY_COUNTRY.get(key, ())


def from_windows(name: str, territory: str | None = None) -> str | None:
    """Map a Windows timezone name to its canonical IANA ID using CLDR ``windowsZones.json``."""
    key = _ascii_upper(name)
    if key is None:
        return None
    entry = _BY_WINDOWS.get(key)
    if entry is None:
        return None
    default_id, territories = entry
    if territory is not None:
        cc = _ascii_upper(territory)
        if cc is not None:
            override = territories.get(cc)
            if override is not None:
                return override
    return default_id


def to_windows(zone_id: str) -> str | None:
    """Map an IANA timezone ID (canonical, legacy alias, ``UTC``, or ``Etc/UTC``) to Windows."""
    key = _ascii_upper(zone_id)
    if key is None:
        return None
    if key in ("UTC", "ETC/UTC"):
        return "UTC"
    zone = resolve(zone_id)
    return zone.windows if zone is not None else None


def nearest(coords: Coordinates) -> tuple[Zone, float] | None:
    """Return the nearest canonical IANA timezone and WGS-84 Haversine distance in kilometers."""
    lat, lon = coords.latitude, coords.longitude
    if not (math.isfinite(lat) and math.isfinite(lon) and abs(lat) <= 90.0 and abs(lon) <= 180.0):
        return None
    best_zone: Zone | None = None
    best_dist = math.inf
    for zone in ZONES:
        dist = coords.distance_km(zone.coordinates)
        if dist < best_dist:
            best_dist = dist
            best_zone = zone
    if best_zone is None:
        return None
    return best_zone, best_dist
