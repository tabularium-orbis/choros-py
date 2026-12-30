"""Country-level travel, electrical, plug/socket, and emergency number metadata."""

from __future__ import annotations

import functools
import re

from ._generated_travel import (
    BY_COUNTRY,
    BY_DRIVING_SIDE,
    BY_PLUG_TYPE,
    ELECTRICAL_SUPPLIES,
    PLUG_DESCRIPTIONS,
    PLUG_USAGES,
    PLUGS,
    SOCKETS,
    TRAVEL,
)
from ._models import ElectricalSupply, PlugInfo, PlugUsage, SocketInfo, TravelInfo
from ._text import code_key


def all() -> tuple[TravelInfo, ...]:
    """Return all country travel profiles, sorted by country code."""
    return TRAVEL


def by_country(country: str) -> TravelInfo | None:
    """Find travel, emergency, and electrical standards for ``country``."""
    return BY_COUNTRY.get(code_key(country))


def by_driving_side(side: str) -> tuple[TravelInfo, ...]:
    """Return all countries driving on ``side`` (``"left"`` or ``"right"``)."""
    trimmed = side.strip()
    if not trimmed or not trimmed.isascii():
        return ()
    return BY_DRIVING_SIDE.get(trimmed.lower(), ())


def by_plug_type(plug: str) -> tuple[TravelInfo, ...]:
    """Return all countries using plug classification ``plug`` (``"A"``–``"O"``)."""
    return BY_PLUG_TYPE.get(code_key(plug), ())


def electrical_supplies(country: str) -> tuple[ElectricalSupply, ...]:
    """Return primary and documented alternative electrical supplies for ``country``."""
    return ELECTRICAL_SUPPLIES.get(code_key(country), ())


def plug_details(plug: str) -> PlugInfo | None:
    """Return plug specification and variants for ``plug`` (``"A"``–``"O"``)."""
    return PLUGS.get(code_key(plug))


def plug_description(plug: str, locale: str) -> str | None:
    """Return the plug description in English (``en``), Portuguese (``pt``), or Spanish (``es``)."""
    descs = PLUG_DESCRIPTIONS.get(code_key(plug))
    if descs is None:
        return None
    trimmed = locale.strip()
    for sep in ("-", "_"):
        idx = trimmed.find(sep)
        if idx >= 0:
            trimmed = trimmed[:idx]
    if not trimmed or not trimmed.isascii():
        return None
    return descs.get(trimmed.lower())


def socket_details(socket: str) -> SocketInfo | None:
    """Return common physical fit information for socket family ``socket`` (``"A"``–``"O"``)."""
    return SOCKETS.get(code_key(socket))


def plug_usages(country: str) -> tuple[PlugUsage, ...]:
    """Return one :class:`PlugUsage` entry per plug family in ``country``'s catalog order."""
    return PLUG_USAGES.get(code_key(country), ())


@functools.lru_cache(maxsize=256)
def _compile_pattern(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern)


def is_emergency_number(country: str, number: str) -> bool:
    """Report whether ``number`` is a recognized emergency short number in ``country``."""
    info = by_country(country)
    if info is None or not info.emergency_pattern:
        return False
    digits: list[str] = []
    for ch in number:
        if "0" <= ch <= "9":
            digits.append(ch)
        elif ch not in (" ", "-", "\t"):
            return False
    if not digits:
        return False
    return _compile_pattern(info.emergency_pattern).fullmatch("".join(digits)) is not None


__all__ = [
    "all",
    "by_country",
    "by_driving_side",
    "by_plug_type",
    "electrical_supplies",
    "is_emergency_number",
    "plug_description",
    "plug_details",
    "plug_usages",
    "socket_details",
]
