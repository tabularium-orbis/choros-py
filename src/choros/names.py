"""Offline localized CLDR display names and native country endonyms."""

from __future__ import annotations

from dataclasses import dataclass

from . import timezone
from ._generated_names import (
    COUNTRIES_BY_LOCALE,
    CURRENCIES_BY_LOCALE,
    GROUPS_BY_LOCALE,
    LANGUAGES_BY_LOCALE,
    LOCALE_ALIASES,
    NATIVE_COUNTRIES,
    NATIVE_LANGUAGES,
    PARENT_LOCALES,
    REGIONS_BY_LOCALE,
    SCRIPTS_BY_LOCALE,
    SUPPORTED_LOCALES,
    SYMBOLS_BY_LOCALE,
    TIMEZONE_CITIES_BY_LOCALE,
)


@dataclass(frozen=True, slots=True)
class Entry:
    """Localized country display name and optional short and variant forms."""

    name: str
    short: str = ""
    variant: str = ""


def _ascii_code(value: str) -> str:
    value = value.strip()
    return value.upper() if value.isascii() else ""


def _fallback_chain(tag: str) -> tuple[str, ...]:
    raw = tag.strip()
    if not raw:
        return ()
    parts: list[str] = []
    for part in raw.replace("_", "-").split("-"):
        if len(part) == 1:
            break
        parts.append(part)
    if not parts or not parts[0].isascii() or not parts[0].isalpha():
        return ()
    lang = LOCALE_ALIASES.get(parts[0].lower(), parts[0].lower())
    script = next((p.title() for p in parts[1:] if len(p) == 4 and p.isascii() and p.isalpha()), "")
    region = next(
        (
            p.upper()
            for p in parts[1:]
            if (len(p) == 2 and p.isascii() and p.isalpha())
            or (len(p) == 3 and p.isascii() and p.isdigit())
        ),
        "",
    )
    chain: list[str] = []

    def add(key: str) -> None:
        if key not in chain:
            chain.append(key)

    def add_parent(key: str) -> None:
        parent = PARENT_LOCALES.get(key)
        if parent:
            add(parent)

    if script and region:
        full = f"{lang}-{script}-{region}"
        add(full)
        add_parent(full)
    if script:
        ls = f"{lang}-{script}"
        add(ls)
        add_parent(ls)
        if lang == "zh" and script == "Hans":
            add("zh")
    if region:
        lr = f"{lang}-{region}"
        add(lr)
        add_parent(lr)
        if lang == "zh" and region in ("TW", "HK", "MO"):
            add("zh-Hant")
    add_parent(lang)
    add(lang)
    return tuple(chain)


def supported_locales() -> tuple[str, ...]:
    """Return the BCP 47 locales bundled with the CLDR name tables."""
    return SUPPORTED_LOCALES


def _lookup(table: dict[str, dict[str, object]], code: str, locale: str) -> object | None:
    exact = table.get(locale)
    if exact is not None and code in exact:
        return exact[code]
    for candidate in _fallback_chain(locale):
        if candidate != locale:
            rows = table.get(candidate)
            if rows is not None and code in rows:
                return rows[code]
    return None


def country_entry(code: str, locale: str) -> Entry | None:
    """Find a localized country entry, resolving BCP 47 locale fallback."""
    value = _lookup(COUNTRIES_BY_LOCALE, _ascii_code(code), locale)
    if not isinstance(value, dict):
        return None
    alt = value.get("Alt")
    if not isinstance(alt, dict):
        alt = {}
    return Entry(str(value["Name"]), str(alt.get("Short", "")), str(alt.get("Variant", "")))


def country(code: str, locale: str) -> str | None:
    """Return the localized country display name, or ``None`` when unavailable."""
    entry = country_entry(code, locale)
    return entry.name if entry is not None and entry.name else None


def country_short(code: str, locale: str) -> str | None:
    """Return the localized short country name, falling back to its display name."""
    entry = country_entry(code, locale)
    if entry is None:
        return None
    return entry.short or entry.name or None


def region(code: str, locale: str) -> str | None:
    """Return the localized CLDR name for a UN M.49 region code."""
    return _lookup(REGIONS_BY_LOCALE, code.strip(), locale)  # type: ignore[return-value]


def group(code: str, locale: str) -> str | None:
    """Return the localized display name for a geopolitical or economic group code."""
    return _lookup(GROUPS_BY_LOCALE, _ascii_code(code), locale)  # type: ignore[return-value]


def currency(code: str, locale: str) -> str | None:
    """Return the localized CLDR name for an ISO 4217 currency code."""
    key = _ascii_code(code)
    return _lookup(CURRENCIES_BY_LOCALE, key, locale)  # type: ignore[return-value]


def currency_symbol(code: str, locale: str) -> str | None:
    """Return the localized CLDR symbol for an ISO 4217 currency code."""
    key = _ascii_code(code)
    return _lookup(SYMBOLS_BY_LOCALE, key, locale)  # type: ignore[return-value]


def language(code: str, locale_tag: str) -> str | None:
    """Return the localized CLDR display name for an ISO 639 language code."""
    value = _lookup(LANGUAGES_BY_LOCALE, code, locale_tag)
    if isinstance(value, str):
        return value
    from . import locale as locale_mod

    lang = locale_mod.by_language(code)
    if lang is not None and lang.code != code:
        return _lookup(LANGUAGES_BY_LOCALE, lang.code, locale_tag)  # type: ignore[return-value]
    return None


def script(code: str, locale_tag: str) -> str | None:
    """Return the localized CLDR display name for an ISO 15924 script code."""
    value = _lookup(SCRIPTS_BY_LOCALE, code, locale_tag)
    if isinstance(value, str):
        return value
    trimmed = code.strip()
    if not trimmed or not trimmed.isascii():
        return None
    norm = trimmed[0].upper() + trimmed[1:].lower()
    if norm != code:
        return _lookup(SCRIPTS_BY_LOCALE, norm, locale_tag)  # type: ignore[return-value]
    return None


def timezone_city(zone_id: str, locale: str) -> str | None:
    """Return a localized timezone exemplar city, resolving legacy IANA aliases."""
    value = _lookup(TIMEZONE_CITIES_BY_LOCALE, zone_id.strip(), locale)
    if isinstance(value, str):
        return value
    canonical = timezone.canonical(zone_id)
    if canonical is None:
        return None
    if canonical != zone_id.strip():
        value = _lookup(TIMEZONE_CITIES_BY_LOCALE, canonical, locale)
        if isinstance(value, str):
            return value
    if not any(candidate in SUPPORTED_LOCALES for candidate in _fallback_chain(locale)):
        return None
    return canonical.rsplit("/", 1)[-1].replace("_", " ")


def native_country(code: str) -> str | None:
    """Return a country's CLDR endonym in its preferred official language."""
    return NATIVE_COUNTRIES.get(_ascii_code(code))


def native_language(code: str) -> str | None:
    """Return a language's CLDR native endonym (resolving ISO 639-2/3 aliases)."""
    hit = NATIVE_LANGUAGES.get(code)
    if hit is not None:
        return hit
    from . import locale as locale_mod

    lang = locale_mod.by_language(code)
    if lang is not None and lang.code != code:
        return NATIVE_LANGUAGES.get(lang.code)
    return None


__all__ = [
    "Entry",
    "country",
    "country_entry",
    "country_short",
    "currency",
    "currency_symbol",
    "group",
    "language",
    "native_country",
    "native_language",
    "region",
    "script",
    "supported_locales",
    "timezone_city",
]
