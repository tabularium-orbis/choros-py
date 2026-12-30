"""Country-level geographic topology and spatial queries."""

from __future__ import annotations

import math

from . import country as _country
from ._generated_geo import BORDERS, LANDLOCKED
from ._models import Coordinates, Country
from ._text import code_key

_LANDLOCKED_SET: frozenset[str] = frozenset(LANDLOCKED)


def neighbors(country: str) -> tuple[str, ...]:
    """Return sorted ISO 3166-1 alpha-2 codes sharing a land border with ``country``."""
    return BORDERS.get(code_key(country), ())


def neighbor_countries(country: str) -> tuple[Country, ...]:
    """Return full :class:`Country` entries for all land-border neighbors of ``country``."""
    out: list[Country] = []
    for code in neighbors(country):
        entry = _country.by_alpha2(code)
        if entry is not None:
            out.append(entry)
    return tuple(out)


def shares_border(a: str, b: str) -> bool:
    """Report whether countries ``a`` and ``b`` share a land border."""
    b_key = code_key(b)
    if not b_key:
        return False
    return b_key in BORDERS.get(code_key(a), ())


def is_landlocked(country: str) -> bool:
    """Report whether ``country`` has no direct access to the open ocean."""
    return code_key(country) in _LANDLOCKED_SET


def has_land_borders(country: str) -> bool:
    """Report whether ``country`` shares at least one land border."""
    return bool(neighbors(country))


def landlocked() -> tuple[str, ...]:
    """Return all landlocked country and territory codes, sorted by alpha-2."""
    return LANDLOCKED


def _endpoints(a: str, b: str) -> tuple[Coordinates, Coordinates] | None:
    ca = _country.by_alpha2(a)
    cb = _country.by_alpha2(b)
    if ca is None or cb is None or ca.coordinates is None or cb.coordinates is None:
        return None
    return ca.coordinates, cb.coordinates


def distance_km(a: str, b: str) -> float | None:
    """Return the great-circle distance in kilometers between ``a`` and ``b``."""
    pair = _endpoints(a, b)
    if pair is None:
        return None
    return pair[0].distance_km(pair[1])


def distance_miles(a: str, b: str) -> float | None:
    """Return the great-circle distance in statute miles between ``a`` and ``b``."""
    pair = _endpoints(a, b)
    if pair is None:
        return None
    return pair[0].distance_miles(pair[1])


def bearing(a: str, b: str) -> float | None:
    """Return the initial compass bearing in degrees ``[0, 360)`` from ``a`` to ``b``."""
    pair = _endpoints(a, b)
    if pair is None:
        return None
    return pair[0].bearing(pair[1])


def nearest(coords: Coordinates) -> tuple[Country, float] | None:
    """Return the closest country and distance in kilometers to ``coords``.

    Returns ``None`` for non-finite coordinates or values outside ±90° latitude
    and ±180° longitude.
    """
    if not (
        math.isfinite(coords.latitude)
        and math.isfinite(coords.longitude)
        and abs(coords.latitude) <= 90.0
        and abs(coords.longitude) <= 180.0
    ):
        return None
    best: Country | None = None
    best_dist = math.inf
    for entry in _country.all():
        if entry.coordinates is None:
            continue
        dist = coords.distance_km(entry.coordinates)
        if dist < best_dist:
            best_dist = dist
            best = entry
    if best is None:
        return None
    return best, best_dist


__all__ = [
    "bearing",
    "distance_km",
    "distance_miles",
    "has_land_borders",
    "is_landlocked",
    "landlocked",
    "nearest",
    "neighbor_countries",
    "neighbors",
    "shares_border",
]
