"""ISO 639 languages, ISO 15924 scripts, BCP 47 parsing, and Accept-Language negotiation."""

from __future__ import annotations

from collections.abc import Sequence

from . import country
from ._generated_locales import (
    LANGUAGE_ALIASES,
    LANGUAGES,
    LIKELY_SUBTAGS,
    REGIONS,
    SCRIPTS,
    SPOKEN_BY_COUNTRY,
)
from ._models import CountryLanguage, Language, Script, Tag, WeightedTag
from ._text import code_key


class InvalidTagError(ValueError):
    """Raised when a BCP 47 language tag is invalid or contains an unknown subtag."""


_BY_LANGUAGE: dict[str, Language] = {lang.code: lang for lang in LANGUAGES}
_BY_SCRIPT: dict[str, Script] = {sc.code: sc for sc in SCRIPTS}
_REGIONS_SET: frozenset[str] = frozenset(REGIONS)
_BY_COUNTRY_LISTS: dict[str, list[Language]] = {}
for _lang in LANGUAGES:
    for _cc in _lang.countries:
        _BY_COUNTRY_LISTS.setdefault(_cc, []).append(_lang)
_BY_COUNTRY: dict[str, tuple[Language, ...]] = {
    _cc: tuple(_items) for _cc, _items in _BY_COUNTRY_LISTS.items()
}
del _BY_COUNTRY_LISTS


def _title_case_ascii(value: str) -> str:
    if not value or not value.isascii():
        return value
    return value[0].upper() + value[1:].lower()


def _is_valid_variant(value: str) -> bool:
    if len(value) == 4:
        if not ("0" <= value[0] <= "9"):
            return False
    elif not (5 <= len(value) <= 8):
        return False
    return value.isascii() and value.isalnum()


def _canonical_language(code: str) -> str:
    return LANGUAGE_ALIASES.get(code, code)


def all_languages() -> tuple[Language, ...]:
    """Return all ISO 639 languages sorted by canonical code."""
    return LANGUAGES


def all_scripts() -> tuple[Script, ...]:
    """Return all ISO 15924 scripts sorted by code."""
    return SCRIPTS


def is_valid_language(code: str) -> bool:
    """Report whether ``code`` is a recognized canonical lowercase ISO 639 code or alias."""
    return code in _BY_LANGUAGE or code in LANGUAGE_ALIASES


def is_valid_script(code: str) -> bool:
    """Report whether ``code`` is a recognized canonical Title Case ISO 15924 script code."""
    return code in _BY_SCRIPT


def by_language(code: str) -> Language | None:
    """Find a language by ISO 639-1/2/3 code (including bibliographic aliases)."""
    hit = _BY_LANGUAGE.get(code)
    if hit is not None:
        return hit
    trimmed = code.strip()
    if not trimmed or not trimmed.isascii():
        return None
    lower = trimmed.lower()
    hit = _BY_LANGUAGE.get(lower)
    if hit is not None:
        return hit
    canon = LANGUAGE_ALIASES.get(lower)
    return _BY_LANGUAGE.get(canon) if canon is not None else None


def by_script(code: str) -> Script | None:
    """Find a script by 4-letter ISO 15924 code."""
    hit = _BY_SCRIPT.get(code)
    if hit is not None:
        return hit
    trimmed = code.strip()
    if not trimmed or not trimmed.isascii():
        return None
    return _BY_SCRIPT.get(_title_case_ascii(trimmed))


def likely_script(code: str) -> Script | None:
    """Return the default ISO 15924 script for ``code`` using CLDR ``likelySubtags``."""
    lang = by_language(code)
    if lang is None:
        return None
    maximized = _tag_maximize(Tag(language=lang.code))
    if not maximized.script:
        return None
    return by_script(maximized.script)


def by_country(country_code: str) -> tuple[Language, ...]:
    """Return nationwide official and de facto official languages for ``country_code``."""
    return _BY_COUNTRY.get(code_key(country_code), ())


def spoken_in(country_code: str) -> tuple[CountryLanguage, ...]:
    """Return CLDR ``territoryInfo`` speaker entries for ``country_code``."""
    return SPOKEN_BY_COUNTRY.get(code_key(country_code), ())


def official_in(country_code: str) -> tuple[Language, ...]:
    """Return languages with official or official-regional status in ``country_code``."""
    out: list[Language] = []
    for entry in spoken_in(country_code):
        if not entry.status:
            continue
        lang = by_language(entry.language)
        if lang is not None:
            out.append(lang)
    return tuple(out)


def parse_bcp47(tag: str) -> Tag:
    """Parse and validate a BCP 47 language tag (supporting ``-`` and ``_`` separators)."""
    raw = tag.strip()
    if not raw:
        raise InvalidTagError("locale: invalid BCP 47 tag: empty tag")
    normalized = raw.replace("_", "-")

    lang = ""
    script: str | None = None
    region: str | None = None
    region_m49: str | None = None
    variants: list[str] = []
    stage = 0

    for part in normalized.split("-"):
        if not part:
            raise InvalidTagError(f"locale: invalid BCP 47 tag: empty subtag in {tag!r}")
        if stage == 0:
            if not (part.isascii() and part.isalpha() and len(part) in (2, 3)):
                raise InvalidTagError(f"locale: invalid BCP 47 tag: invalid language {part!r}")
            low = part.lower()
            if not is_valid_language(low):
                raise InvalidTagError(f"locale: invalid BCP 47 tag: unknown language {part!r}")
            lang = low
            stage = 1
        elif stage in (1, 2):
            if stage == 1 and len(part) == 4 and part.isascii() and part.isalpha():
                sc = _title_case_ascii(part)
                if not is_valid_script(sc):
                    raise InvalidTagError(f"locale: invalid BCP 47 tag: unknown script {part!r}")
                script = sc
                stage = 2
                continue
            if len(part) == 2 and part.isascii() and part.isalpha():
                a2 = part.upper()
                if country.by_alpha2(a2) is None:
                    raise InvalidTagError(f"locale: invalid BCP 47 tag: unknown region {part!r}")
                region = a2
            elif len(part) == 3 and part.isascii() and part.isdigit():
                if part not in _REGIONS_SET:
                    raise InvalidTagError(f"locale: invalid BCP 47 tag: unknown M.49 {part!r}")
                region_m49 = part
            else:
                if not _is_valid_variant(part):
                    raise InvalidTagError(f"locale: invalid BCP 47 tag: invalid variant {part!r}")
                variants.append(part.lower())
            stage = 3
        else:
            if not _is_valid_variant(part):
                raise InvalidTagError(f"locale: invalid BCP 47 tag: invalid variant {part!r}")
            variants.append(part.lower())

    if len(set(variants)) != len(variants):
        raise InvalidTagError(f"locale: invalid BCP 47 tag: repeated variant in {tag!r}")
    return Tag(
        language=lang,
        script=script,
        region=region,
        region_m49=region_m49,
        variants=tuple(variants),
    )


def _tag_is_valid(tag: Tag) -> bool:
    if not is_valid_language(tag.language):
        return False
    if tag.script is not None and not is_valid_script(tag.script):
        return False
    if tag.region is not None and tag.region_m49 is not None:
        return False
    if tag.region is not None:
        rec = country.by_alpha2(tag.region)
        if rec is None or rec.alpha2 != tag.region:
            return False
    if tag.region_m49 is not None and tag.region_m49 not in _REGIONS_SET:
        return False
    for v in tag.variants:
        if not _is_valid_variant(v) or v != v.lower():
            return False
    return len(set(tag.variants)) == len(tag.variants)


def _parse_likely_target(target: str) -> tuple[str, str | None, str | None, str | None]:
    lang = ""
    script: str | None = None
    region: str | None = None
    m49: str | None = None
    for part in target.split("-"):
        if not lang:
            lang = part.lower()
        elif script is None and len(part) == 4 and part.isascii() and part.isalpha():
            script = _title_case_ascii(part)
        elif region is None and len(part) == 2 and part.isascii() and part.isalpha():
            region = part.upper()
        elif m49 is None and len(part) == 3 and part.isascii() and part.isdigit():
            m49 = part
    return lang, script, region, m49


def _same_core(a: Tag, b: Tag) -> bool:
    return (
        a.language == b.language
        and a.script == b.script
        and a.region == b.region
        and a.region_m49 == b.region_m49
    )


def _tag_maximize(tag: Tag) -> Tag:
    lang = tag.language.lower() if tag.language.isascii() else tag.language
    script = (
        _title_case_ascii(tag.script)
        if tag.script is not None and len(tag.script) == 4
        else tag.script
    )
    region_val = (
        (tag.region.upper() if tag.region.isascii() else tag.region)
        if tag.region is not None
        else None
    )
    region_str = region_val if region_val is not None else tag.region_m49
    lookup_lang = _canonical_language(lang) if lang else "und"

    matched: str | None = None
    if script and region_str:
        matched = LIKELY_SUBTAGS.get(f"{lookup_lang}-{script}-{region_str}")
    if matched is None and script:
        matched = LIKELY_SUBTAGS.get(f"{lookup_lang}-{script}")
    if matched is None and region_str:
        matched = LIKELY_SUBTAGS.get(f"{lookup_lang}-{region_str}")
    if matched is None:
        matched = LIKELY_SUBTAGS.get(lookup_lang)
    if matched is None and script:
        matched = LIKELY_SUBTAGS.get(f"und-{script}")
    if matched is None and region_str:
        matched = LIKELY_SUBTAGS.get(f"und-{region_str}")
    if matched is None:
        matched = LIKELY_SUBTAGS.get("und")

    out_lang = lang
    out_script = script
    out_region = region_val
    out_m49 = tag.region_m49
    if matched:
        m_lang, m_script, m_region, m_m49 = _parse_likely_target(matched)
        if not out_lang or out_lang == "und":
            out_lang = m_lang
        if out_script is None:
            out_script = m_script
        if out_region is None and out_m49 is None:
            out_region = m_region
            out_m49 = m_m49
    return Tag(
        language=out_lang,
        script=out_script,
        region=out_region,
        region_m49=out_m49,
        variants=tag.variants,
    )


def _tag_minimize(tag: Tag) -> Tag:
    maximized = _tag_maximize(tag)
    candidates = (
        Tag(language=maximized.language),
        Tag(language=maximized.language, region=maximized.region, region_m49=maximized.region_m49),
        Tag(language=maximized.language, script=maximized.script),
    )
    for cand in candidates:
        if _same_core(_tag_maximize(cand), maximized):
            return Tag(
                language=cand.language,
                script=cand.script,
                region=cand.region,
                region_m49=cand.region_m49,
                variants=tag.variants,
            )
    return Tag(
        language=maximized.language,
        script=maximized.script,
        region=maximized.region,
        region_m49=maximized.region_m49,
        variants=tag.variants,
    )


def _tag_script_direction(tag: Tag) -> str:
    sc = tag.script if tag.script is not None else _tag_maximize(tag).script
    if sc is not None:
        rec = by_script(sc)
        if rec is not None:
            return rec.direction
    return "LTR"


def _parse_weight(param: str) -> float | None:
    if "=" not in param:
        return None
    key, raw = param.strip().split("=", 1)
    if not (key.isascii() and key.lower() == "q"):
        return None
    if "." in raw:
        whole, fraction = raw.split(".", 1)
    else:
        whole, fraction = raw, ""
    if whole not in ("0", "1") or len(fraction) > 3:
        return None
    for ch in fraction:
        if not ("0" <= ch <= "9") or (whole == "1" and ch != "0"):
            return None
    try:
        return float(raw)
    except ValueError:
        return None


def parse_accept_language(header: str) -> tuple[WeightedTag, ...]:
    """Parse an HTTP ``Accept-Language`` header into weighted entries sorted by descending q."""
    if not header.strip():
        return ()
    out: list[WeightedTag] = []
    for raw_item in header.split(","):
        item = raw_item.strip()
        if not item:
            continue
        if ";" in item:
            tag_part, param = item.split(";", 1)
            tag_part = tag_part.strip()
            q = _parse_weight(param)
            if q is None:
                continue
        else:
            tag_part = item
            q = 1.0
        if not tag_part:
            continue
        if tag_part == "*":
            out.append(WeightedTag(tag=None, quality=q, wildcard=True))
            continue
        try:
            parsed = parse_bcp47(tag_part)
        except InvalidTagError:
            continue
        out.append(WeightedTag(tag=parsed, quality=q, wildcard=False))
    out.sort(key=lambda w: w.quality, reverse=True)
    return tuple(out)


def _range_specificity(pref: WeightedTag, supported: Tag) -> int:
    if pref.wildcard:
        return 0
    t = pref.tag
    if t is None:
        return -1
    if (
        t.language != supported.language
        or (t.script is not None and t.script != supported.script)
        or (t.region is not None and t.region != supported.region)
        or (t.region_m49 is not None and t.region_m49 != supported.region_m49)
        or len(t.variants) > len(supported.variants)
        or supported.variants[: len(t.variants)] != t.variants
    ):
        return -1
    n = 1 + len(t.variants)
    if t.script is not None:
        n += 1
    if t.region is not None or t.region_m49 is not None:
        n += 1
    return n


def match_accept_language(header: str, supported: Sequence[Tag]) -> Tag | None:
    """Negotiate the best matching :class:`Tag` from ``supported`` for an ``Accept-Language`` header."""
    if not supported:
        return None
    prefs_raw = parse_accept_language(header)
    if not prefs_raw:
        return None

    prefs: list[WeightedTag] = []
    for p in prefs_raw:
        if p.tag is not None:
            canon_tag = Tag(
                language=_canonical_language(p.tag.language),
                script=p.tag.script,
                region=p.tag.region,
                region_m49=p.tag.region_m49,
                variants=p.tag.variants,
            )
            prefs.append(WeightedTag(tag=canon_tag, quality=p.quality, wildcard=False))
        else:
            prefs.append(p)

    has_exclusions = prefs[-1].quality == 0.0
    sups: list[tuple[Tag, str, Tag]] = []
    for s in supported:
        lower_lang = s.language.lower() if s.language.isascii() else s.language
        normalized = Tag(
            language=_canonical_language(lower_lang),
            script=s.script,
            region=s.region,
            region_m49=s.region_m49,
            variants=s.variants,
        )
        maximized = _tag_maximize(normalized)
        if has_exclusions:
            match_tag = (
                Tag(
                    language="und",
                    script=maximized.script,
                    region=maximized.region,
                    region_m49=maximized.region_m49,
                    variants=maximized.variants,
                )
                if normalized.language == "und"
                else maximized
            )
            allow, deny = -1, -1
            for p in prefs:
                spec = _range_specificity(p, match_tag)
                if p.quality == 0.0:
                    deny = max(deny, spec)
                else:
                    allow = max(allow, spec)
            if deny >= 0 and deny >= allow:
                continue
        sups.append((s, str(normalized), maximized))
    if not sups:
        return None

    for p in prefs:
        if p.quality <= 0.0:
            continue
        if p.wildcard:
            return sups[0][0]
        if p.tag is None:
            continue
        p_canon = str(p.tag)
        p_max = _tag_maximize(p.tag)
        for raw_s, canon_s, _ in sups:
            if canon_s == p_canon:
                return raw_s
        for raw_s, _, max_s in sups:
            if _same_core(max_s, p_max):
                return raw_s
        for raw_s, _, max_s in sups:
            if max_s.language == p_max.language and max_s.script == p_max.script:
                return raw_s
        for raw_s, _, max_s in sups:
            if max_s.language == p_max.language:
                return raw_s
    return None


__all__ = [
    "CountryLanguage",
    "InvalidTagError",
    "Language",
    "Script",
    "Tag",
    "WeightedTag",
    "all_languages",
    "all_scripts",
    "by_country",
    "by_language",
    "by_script",
    "is_valid_language",
    "is_valid_script",
    "likely_script",
    "match_accept_language",
    "official_in",
    "parse_accept_language",
    "parse_bcp47",
    "spoken_in",
]
