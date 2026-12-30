"""Ranked, typo-tolerant offline search across countries, currencies, subdivisions, and IANA timezones."""

from __future__ import annotations

from collections.abc import Sequence

from . import country, currency
from ._generated import COUNTRIES, CURRENCIES
from ._generated_search import (
    COUNTRY_BY_CALLING_CODE,
    COUNTRY_BY_FIFA,
    COUNTRY_BY_IOC,
    COUNTRY_BY_TLD,
    COUNTRY_LABELS,
    CURRENCY_BY_SYMBOL,
    CURRENCY_BY_SYMBOL_LOWER,
    CURRENCY_LABELS,
    TIMEZONE_COUNTRY_INDICES,
    TIMEZONE_LABELS,
)
from ._models import Country, Currency, Group, Language, Script, Subdivision, Zone
from ._text import rune_mask, words

_NO_MATCH = 5


def _one_edit(a: str, b: str) -> bool:
    """Linear-time single-edit check (substitution, insertion, deletion, adjacent transposition)."""
    if abs(len(a) - len(b)) > 1:
        return False
    limit = min(len(a), len(b))
    for i in range(limit):
        if a[i] != b[i]:
            if a[i + 1 :] == b[i + 1 :] or a[i + 1 :] == b[i:] or a[i:] == b[i + 1 :]:
                return True
            return (
                i + 1 < len(a)
                and i + 1 < len(b)
                and a[i] == b[i + 1]
                and a[i + 1] == b[i]
                and a[i + 2 :] == b[i + 2 :]
            )
    return abs(len(a) - len(b)) == 1


def _best_rank(
    q: str, word: str, length: int, q_mask: int, labels: tuple[tuple[int, str], ...]
) -> int:
    best = _NO_MATCH
    for l_mask, text in labels:
        missing = q_mask & ~l_mask
        if missing and (length < 4 or (missing & (missing - 1))):
            continue
        if text == q:
            return 0
        if text.startswith(q):
            r = 1
        elif length >= 2 and word in text:
            r = 2
        elif length >= 3 and q in text:
            r = 3
        elif length >= 4 and _one_edit(q, text):
            r = 4
        else:
            r = _NO_MATCH
        best = min(best, r)
    return best


def _exact_countries(raw: str) -> tuple[Country, ...] | None:
    if raw.startswith("."):
        if raw.isascii():
            idx = COUNTRY_BY_TLD.get(raw.lower())
            if idx is not None:
                return (COUNTRIES[idx],)
        return None
    if raw.isascii():
        n = len(raw)
        if n == 2:
            hit = country.by_alpha2(raw)
            return (hit,) if hit is not None else None
        if n == 3:
            if "0" <= raw[0] <= "9":
                hit = country.by_numeric(raw)
                return (hit,) if hit is not None else None
            upper = raw.upper()
            matches: list[Country] = []
            extras: list[Country] = []
            a3 = country.by_alpha3(upper)
            if a3 is not None:
                matches.append(a3)
            for table in (COUNTRY_BY_IOC, COUNTRY_BY_FIFA):
                idx = table.get(upper)
                if idx is None:
                    continue
                rec = COUNTRIES[idx]
                if matches and matches[0].alpha2 == rec.alpha2:
                    continue
                if any(existing.alpha2 == rec.alpha2 for existing in extras):
                    continue
                extras.append(rec)
            if len(extras) > 1:
                extras.sort(key=lambda c: c.alpha2)
            matches.extend(extras)
            return tuple(matches) if matches else None
        return None
    if len(raw) == 2:
        a, b = ord(raw[0]), ord(raw[1])
        reg_a = 0x1F1E6
        if reg_a <= a < reg_a + 26 and reg_a <= b < reg_a + 26:
            code = chr(65 + a - reg_a) + chr(65 + b - reg_a)
            hit = country.by_alpha2(code)
            return (hit,) if hit is not None else None
    return None


def countries(query: str) -> tuple[Country, ...]:
    """Search countries by exact identifier, flag, TLD, calling code, or ranked multilingual text."""
    raw = query.strip()
    if not raw:
        return ()
    if raw.startswith("+"):
        indices = COUNTRY_BY_CALLING_CODE.get(raw[1:])
        return tuple(COUNTRIES[i] for i in indices) if indices else ()
    exact = _exact_countries(raw)
    if exact is not None:
        return exact
    q = words(raw)
    if not q:
        return ()
    word = " " + q
    length = len(q)
    q_mask = rune_mask(q)
    hits: list[tuple[int, int]] = []
    for idx, labels in enumerate(COUNTRY_LABELS):
        r = _best_rank(q, word, length, q_mask, labels)
        if r < _NO_MATCH:
            hits.append((r, idx))
    hits.sort()
    return tuple(COUNTRIES[idx] for _, idx in hits)


def currencies(query: str) -> tuple[Currency, ...]:
    """Search ISO 4217 currencies by code, numeric code, symbol, or ranked multilingual text."""
    raw = query.strip()
    if not raw:
        return ()
    if raw.isascii() and len(raw) == 3:
        if "0" <= raw[0] <= "9":
            hit = currency.by_numeric(raw)
            if hit is not None:
                return (hit,)
        else:
            hit = currency.by_code(raw)
            if hit is not None:
                return (hit,)
    indices = CURRENCY_BY_SYMBOL.get(raw)
    if indices is None:
        indices = CURRENCY_BY_SYMBOL_LOWER.get(raw.lower())
    if indices:
        return tuple(CURRENCIES[i] for i in indices)
    q = words(raw)
    if not q:
        return ()
    word = " " + q
    length = len(q)
    q_mask = rune_mask(q)
    hits: list[tuple[int, int, int]] = []
    for idx, labels in enumerate(CURRENCY_LABELS):
        r = _best_rank(q, word, length, q_mask, labels)
        if r < _NO_MATCH:
            inactive = 0 if CURRENCIES[idx].countries else 1
            hits.append((r, inactive, idx))
    hits.sort()
    return tuple(CURRENCIES[idx] for _, _, idx in hits)


def timezones(query: str) -> tuple[Zone, ...]:
    """Search canonical IANA timezones by ID, legacy alias, city, comment, or country name."""
    raw = query.strip()
    if not raw:
        return ()
    from . import timezone
    from ._generated_timezones import ZONES

    resolved = timezone.resolve(raw)
    if resolved is not None:
        return (resolved,)
    q = words(raw)
    if not q:
        return ()
    word = " " + q
    length = len(q)
    q_mask = rune_mask(q)
    hits: list[tuple[int, str, int]] = []
    for idx, labels in enumerate(TIMEZONE_LABELS):
        r = _best_rank(q, word, length, q_mask, labels)
        if r == _NO_MATCH:
            secondary = _NO_MATCH
            for c_idx in TIMEZONE_COUNTRY_INDICES[idx]:
                sr = _best_rank(q, word, length, q_mask, COUNTRY_LABELS[c_idx])
                if sr < secondary:
                    secondary = sr
                    if secondary == 0:
                        break
            r = _NO_MATCH + secondary
        if r < _NO_MATCH * 2:
            hits.append((r, ZONES[idx].id, idx))
    hits.sort()
    return tuple(ZONES[idx] for _, _, idx in hits)


def languages(query: str) -> tuple[Language, ...]:
    """Search ISO 639 languages by code (including aliases) or ranked multilingual text."""
    raw = query.strip()
    if not raw:
        return ()
    from . import locale as locale_mod
    from ._generated_locales import LANGUAGES
    from ._generated_search_locales import LANGUAGE_LABELS

    if raw.isascii() and len(raw) in (2, 3):
        hit = locale_mod.by_language(raw)
        if hit is not None:
            return (hit,)
    q = words(raw)
    if not q:
        return ()
    word = " " + q
    length = len(q)
    q_mask = rune_mask(q)
    hits: list[tuple[int, int, int]] = []
    for idx, labels in enumerate(LANGUAGE_LABELS):
        r = _best_rank(q, word, length, q_mask, labels)
        if r < _NO_MATCH:
            hits.append((r, len(LANGUAGES[idx].code), idx))
    hits.sort()
    return tuple(LANGUAGES[idx] for _, _, idx in hits)


def scripts(query: str) -> tuple[Script, ...]:
    """Search ISO 15924 scripts by 4-letter code or ranked multilingual text."""
    raw = query.strip()
    if not raw:
        return ()
    from . import locale as locale_mod
    from ._generated_locales import SCRIPTS
    from ._generated_search_locales import SCRIPT_LABELS

    if raw.isascii() and len(raw) == 4:
        hit = locale_mod.by_script(raw)
        if hit is not None:
            return (hit,)
    q = words(raw)
    if not q:
        return ()
    word = " " + q
    length = len(q)
    q_mask = rune_mask(q)
    hits: list[tuple[int, int]] = []
    for idx, labels in enumerate(SCRIPT_LABELS):
        r = _best_rank(q, word, length, q_mask, labels)
        if r < _NO_MATCH:
            hits.append((r, idx))
    hits.sort()
    return tuple(SCRIPTS[idx] for _, idx in hits)


def groups(query: str) -> tuple[Group, ...]:
    """Search geopolitical and economic groups by code, name, category, or localized labels."""
    raw = query.strip()
    if not raw:
        return ()
    from . import group as group_mod
    from ._generated_groups import GROUPS
    from ._generated_search_locales import GROUP_LABELS

    hit = group_mod.by_code(raw)
    if hit is not None:
        return (hit,)
    q = words(raw)
    if not q:
        return ()
    word = " " + q
    length = len(q)
    q_mask = rune_mask(q)
    hits: list[tuple[int, int]] = []
    for idx, labels in enumerate(GROUP_LABELS):
        r = _best_rank(q, word, length, q_mask, labels)
        if r < _NO_MATCH:
            hits.append((r, idx))
    hits.sort()
    return tuple(GROUPS[idx] for _, idx in hits)


def subdivisions(query: str, countries: Sequence[str] = ()) -> tuple[Subdivision, ...]:
    """Search ISO 3166-2 subdivisions by exact code, optional country-filtered local suffix,
    or ranked text across ISO 3166-2 and Google ``libaddressinput`` subdivision names.
    """
    raw = query.strip()
    if not raw:
        return ()
    from . import subdivision as subdivision_mod
    from ._generated_search_subdivisions import SUBDIVISION_COUNTRY_RANGES, SUBDIVISION_LABELS
    from ._generated_subdivisions import SUBDIVISIONS

    allowed: list[str] = []
    if countries:
        for c in countries:
            entry = country.by_alpha2(c)
            if entry is not None and entry.alpha2 not in allowed:
                allowed.append(entry.alpha2)
        if not allowed:
            return ()

    hit = subdivision_mod.by_code(raw)
    if hit is not None:
        if not allowed or hit.country in allowed:
            return (hit,)
        return ()

    if allowed and "-" not in raw and raw.isascii():
        upper = raw.upper()
        exact: list[Subdivision] = []
        for cc in allowed:
            sub = subdivision_mod.by_code(f"{cc}-{upper}")
            if sub is not None:
                exact.append(sub)
        if exact:
            exact.sort(key=lambda s: s.code)
            return tuple(exact)

    q = words(raw)
    if not q:
        return ()
    word = " " + q
    length = len(q)
    q_mask = rune_mask(q)
    hits: list[tuple[int, int]] = []
    if not allowed:
        for idx, labels in enumerate(SUBDIVISION_LABELS):
            r = _best_rank(q, word, length, q_mask, labels)
            if r < _NO_MATCH:
                hits.append((r, idx))
    else:
        for cc in allowed:
            bounds = SUBDIVISION_COUNTRY_RANGES.get(cc)
            if bounds is None:
                continue
            start, end = bounds
            for idx in range(start, end):
                r = _best_rank(q, word, length, q_mask, SUBDIVISION_LABELS[idx])
                if r < _NO_MATCH:
                    hits.append((r, idx))
    hits.sort()
    return tuple(SUBDIVISIONS[idx] for _, idx in hits)


__all__ = [
    "countries",
    "currencies",
    "groups",
    "languages",
    "scripts",
    "subdivisions",
    "timezones",
]
