"""ITU-T E.164 phone number parsing, validation, classification, RFC 3966, and formatting."""

from __future__ import annotations

import functools
import re

from ._generated_phone import (
    BY_CALLING_CODE,
    BY_COUNTRY,
    FORMATS,
    NATIONAL_PREFIX_RULES,
    PHONE,
    SPECIFIC_PATTERNS,
    TYPE_PATTERNS,
)
from ._models import PhoneMetadata, PhoneNumber
from ._text import code_key

_MAX_EXTENSION_DIGITS = 20
_EXTENSION_MARKERS = (";ext=", "extension", "ext.", "ext", "x")
_NON_GEO_TYPES = (
    "premium_rate",
    "toll_free",
    "shared_cost",
    "voip",
    "personal_number",
    "pager",
    "uan",
    "voicemail",
)


class InvalidNumberError(ValueError):
    """Raised when a phone number or RFC 3966 ``tel:`` URI is invalid."""


def all() -> tuple[PhoneMetadata, ...]:
    """Return all country phone metadata sorted by country code."""
    return PHONE


def by_country(country: str) -> PhoneMetadata | None:
    """Find ``libphonenumber`` dialing metadata for ``country``."""
    return BY_COUNTRY.get(code_key(country))


@functools.lru_cache(maxsize=2048)
def _compile_full(pattern: str) -> re.Pattern[str]:
    return re.compile(f"^(?:{pattern})$")


@functools.lru_cache(maxsize=1024)
def _compile_prefix(pattern: str) -> re.Pattern[str]:
    return re.compile(f"^(?:{pattern})")


def _valid_e164_length(digits: int) -> bool:
    return 4 <= digits <= 15


def _extract_digits(raw: str) -> str | None:
    out: list[str] = []
    for ch in raw:
        if "0" <= ch <= "9":
            out.append(ch)
        elif ch not in (" ", "\t", "-", ".", "(", ")"):
            return None
    return "".join(out)


def _expand_groups(template: str, match: re.Match[str]) -> str:
    out: list[str] = []
    i = 0
    n = len(template)
    while i < n:
        if template[i] == "$" and i + 1 < n:
            if (
                template[i + 1] == "{"
                and i + 3 < n
                and "1" <= template[i + 2] <= "9"
                and template[i + 3] == "}"
            ):
                grp = match.group(int(template[i + 2]))
                if grp is not None:
                    out.append(grp)
                i += 4
                continue
            if "1" <= template[i + 1] <= "9":
                grp = match.group(int(template[i + 1]))
                if grp is not None:
                    out.append(grp)
                i += 2
                continue
        out.append(template[i])
        i += 1
    return "".join(out)


def _match_national(meta: PhoneMetadata, national: str) -> bool:
    if meta.national_lengths and len(national) not in meta.national_lengths:
        return False
    if not meta.national_pattern:
        return bool(national)
    return _compile_full(meta.national_pattern).match(national) is not None


def _apply_national_prefix_rule(country: str, digits: str) -> str | None:
    rule = NATIONAL_PREFIX_RULES.get(country)
    if rule is None:
        return None
    pat, transform = rule
    m = _compile_prefix(pat).match(digits)
    if m is None or m.end() == 0:
        return None
    replacement = ""
    if transform and any(g is not None for g in m.groups()):
        replacement = _expand_groups(transform, m)
    return replacement + digits[m.end() :]


def _normalize_national_input(meta: PhoneMetadata, national: str) -> str | None:
    digits = _extract_digits(national)
    if not digits:
        return None
    if _match_national(meta, digits):
        return digits
    normalized = _apply_national_prefix_rule(meta.country, digits)
    if normalized is not None and _match_national(meta, normalized):
        return normalized
    if meta.national_prefix and digits.startswith(meta.national_prefix):
        stripped = digits[len(meta.national_prefix) :]
        if _match_national(meta, stripped):
            return stripped
    return None


def _classify_digits(meta: PhoneMetadata, digits: str) -> str:
    if not _match_national(meta, digits):
        return ""
    tp = TYPE_PATTERNS.get(meta.country)
    if tp is None:
        return ""
    for kind in _NON_GEO_TYPES:
        pat = tp.get(kind)
        if pat and _compile_full(pat).match(digits) is not None:
            return kind
    fixed_pat = tp.get("fixed_line")
    mobile_pat = tp.get("mobile")
    is_fixed = bool(fixed_pat and _compile_full(fixed_pat).match(digits) is not None)
    is_mobile = bool(mobile_pat and _compile_full(mobile_pat).match(digits) is not None)
    if is_fixed and is_mobile:
        return "fixed_or_mobile"
    if is_fixed:
        return "fixed_line"
    if is_mobile:
        return "mobile"
    return ""


def _match_format_rule(
    meta: PhoneMetadata, digits: str
) -> tuple[tuple[str, str, str, str, str], re.Match[str]] | None:
    rules = FORMATS.get(meta.country)
    if not rules:
        cc_list = BY_CALLING_CODE.get(meta.calling_code)
        if cc_list:
            rules = FORMATS.get(cc_list[0])
    if not rules:
        return None
    for rule in rules:
        pat, _fmt, _intl, leading, _np_rule = rule
        if leading and _compile_prefix(leading).match(digits) is None:
            continue
        m = _compile_full(pat).match(digits)
        if m is not None:
            return rule, m
    return None


def _first_group_index(tmpl: str) -> int:
    for i in range(len(tmpl) - 1):
        if tmpl[i] == "$" and "1" <= tmpl[i + 1] <= "9":
            return i
    return -1


def validate_national(country: str, national: str) -> bool:
    """Report whether ``national`` is a valid national number for ``country``."""
    meta = by_country(country)
    if meta is None:
        return False
    return _normalize_national_input(meta, national) is not None


def classify(country: str, national: str) -> str:
    """Classify ``national`` for ``country`` (e.g. ``"mobile"``, ``"fixed_line"``, or ``""``)."""
    meta = by_country(country)
    if meta is None:
        return ""
    digits = _normalize_national_input(meta, national)
    if digits is None:
        return ""
    return _classify_digits(meta, digits)


def format_e164(country: str, national: str) -> str | None:
    """Format a valid ``national`` number for ``country`` as canonical E.164."""
    meta = by_country(country)
    if meta is None or not meta.calling_code:
        return None
    digits = _normalize_national_input(meta, national)
    if digits is None or not _valid_e164_length(len(meta.calling_code) + len(digits)):
        return None
    return f"+{meta.calling_code}{digits}"


def format_national(country: str, national: str) -> str | None:
    """Format a valid ``national`` number for ``country`` in domestic display format."""
    meta = by_country(country)
    if meta is None:
        return None
    digits = _normalize_national_input(meta, national)
    if digits is None:
        return None
    np = meta.national_prefix or ""
    matched = _match_format_rule(meta, digits)
    if matched is None:
        return np + digits
    rule, m = matched
    _pat, fmt, _intl, _ld, np_rule = rule
    if not fmt:
        return np + digits
    tmpl = fmt
    if np_rule:
        idx = _first_group_index(tmpl)
        if idx >= 0:
            expanded = np_rule.replace("$NP", np).replace("$FG", f"${{{tmpl[idx + 1]}}}")
            tmpl = tmpl[:idx] + expanded + tmpl[idx + 2 :]
    return _expand_groups(tmpl, m)


def format_international(country: str, national: str) -> str | None:
    """Format a valid ``national`` number for ``country`` in international display format."""
    meta = by_country(country)
    if meta is None:
        return None
    digits = _normalize_national_input(meta, national)
    if digits is None or not _valid_e164_length(len(meta.calling_code) + len(digits)):
        return None
    matched = _match_format_rule(meta, digits)
    if matched is None:
        return f"+{meta.calling_code} {digits}"
    rule, m = matched
    _pat, fmt, intl, _ld, _np_rule = rule
    if intl == "NA":
        return f"+{meta.calling_code} {digits}"
    tmpl = intl or fmt
    if not tmpl:
        return f"+{meta.calling_code} {digits}"
    return f"+{meta.calling_code} {_expand_groups(tmpl, m)}"


def format_dialing(from_country: str, to_country: str, national: str) -> str | None:
    """Format the digits to dial from ``from_country`` to ``to_country``."""
    from_meta = by_country(from_country)
    to_meta = by_country(to_country)
    if from_meta is None or to_meta is None:
        return None
    digits = _normalize_national_input(to_meta, national)
    if digits is None:
        return None
    if from_meta.country == to_meta.country or (
        from_meta.calling_code and from_meta.calling_code == to_meta.calling_code
    ):
        return (from_meta.national_prefix or "") + digits
    if (
        not from_meta.international_prefix
        or not to_meta.calling_code
        or not _valid_e164_length(len(to_meta.calling_code) + len(digits))
    ):
        return None
    return f"{from_meta.international_prefix}{to_meta.calling_code}{digits}"


def validate_e164(raw: str) -> bool:
    """Report whether ``raw`` is a valid international E.164 phone number."""
    try:
        parse_e164(raw)
        return True
    except InvalidNumberError:
        return False


def parse_e164_candidates(raw: str) -> tuple[PhoneNumber, ...]:
    """Return plausible territories for an E.164 number in preference order."""
    s = raw.strip()
    if not s.startswith("+"):
        raise InvalidNumberError(f"phone: must start with '+': {raw!r}")
    digits = _extract_digits(s[1:])
    if digits is None or not _valid_e164_length(len(digits)):
        raise InvalidNumberError(f"phone: invalid digits in {raw!r}")

    cc = ""
    candidates: tuple[str, ...] = ()
    for length in range(1, min(4, len(digits))):
        try_cc = digits[:length]
        found = BY_CALLING_CODE.get(try_cc)
        if found:
            cc = try_cc
            candidates = found
            break
    if not candidates:
        raise InvalidNumberError(f"phone: unknown calling code in {raw!r}")

    national = digits[len(cc) :]
    canonical = f"+{digits}"
    leading: list[PhoneNumber] = []
    specific: list[PhoneNumber] = []
    general: list[PhoneNumber] = []
    for a2 in candidates:
        meta = BY_COUNTRY[a2]
        if not _match_national(meta, national):
            continue
        num = PhoneNumber(
            country=a2,
            calling_code=cc,
            national=national,
            e164=canonical,
            type=_classify_digits(meta, national),
        )
        spec_pat = SPECIFIC_PATTERNS.get(a2, "")
        if meta.leading_digits and _compile_prefix(meta.leading_digits).match(national) is not None:
            leading.append(num)
        elif spec_pat and _compile_full(spec_pat).match(national) is not None:
            specific.append(num)
        else:
            general.append(num)

    if leading:
        return tuple(leading + specific)
    if specific:
        return tuple(specific)
    if general:
        return tuple(general)
    raise InvalidNumberError(f"phone: national number {national!r} invalid for +{cc}")


def parse_e164(raw: str) -> PhoneNumber:
    """Parse and validate an international E.164 phone number starting with ``'+'``."""
    return parse_e164_candidates(raw)[0]


def _shared_destination(origin: PhoneMetadata, national: str) -> PhoneNumber | None:
    if not _valid_e164_length(len(origin.calling_code) + len(national)):
        return None
    try:
        candidates = parse_e164_candidates(f"+{origin.calling_code}{national}")
    except InvalidNumberError:
        return None
    for cand in candidates:
        if cand.country != origin.country and cand.type:
            return cand
    return None


def parse(raw: str, default_country: str) -> PhoneNumber:
    """Parse an E.164, international-prefix, or domestic number using ``default_country``."""
    s = raw.strip()
    if not s:
        raise InvalidNumberError("phone: empty input")
    if s.startswith("+"):
        return parse_e164(s)
    meta = by_country(default_country)
    if meta is None or not meta.calling_code:
        raise InvalidNumberError(f"phone: unknown default country {default_country!r}")
    digits = _extract_digits(s)
    if not digits:
        raise InvalidNumberError(f"phone: invalid digits in {raw!r}")

    if meta.international_prefix and digits.startswith(meta.international_prefix):
        rest = digits[len(meta.international_prefix) :]
        if rest:
            try:
                return parse_e164(f"+{rest}")
            except InvalidNumberError:
                pass

    nat = _normalize_national_input(meta, digits)
    if nat is not None and _valid_e164_length(len(meta.calling_code) + len(nat)):
        e164 = f"+{meta.calling_code}{nat}"
        if len(BY_CALLING_CODE.get(meta.calling_code, ())) > 1:
            try:
                candidates = parse_e164_candidates(e164)
            except InvalidNumberError:
                candidates = ()
            if candidates:
                for cand in candidates:
                    if cand.country == meta.country:
                        return cand
                return candidates[0]
        return PhoneNumber(
            country=meta.country,
            calling_code=meta.calling_code,
            national=nat,
            e164=e164,
            type=_classify_digits(meta, nat),
        )

    if len(BY_CALLING_CODE.get(meta.calling_code, ())) > 1:
        if meta.national_prefix and digits.startswith(meta.national_prefix):
            res = _shared_destination(meta, digits[len(meta.national_prefix) :])
            if res is not None:
                return res
        res = _shared_destination(meta, digits)
        if res is not None:
            return res

    raise InvalidNumberError(f"phone: {raw!r} is not valid for {meta.country}")


def _all_ascii_digits(s: str) -> bool:
    for ch in s:
        if not ("0" <= ch <= "9"):
            return False
    return True


def format_rfc3966(e164: str, extension: str = "") -> str | None:
    """Format ``e164`` and optional ``extension`` as an RFC 3966 global ``tel:`` URI."""
    if not e164.startswith("+"):
        return None
    digits = e164[1:]
    if not _all_ascii_digits(digits) or not _valid_e164_length(len(digits)):
        return None
    if not extension:
        return f"tel:{e164}"
    if not _all_ascii_digits(extension) or len(extension) > _MAX_EXTENSION_DIGITS:
        return None
    return f"tel:{e164};ext={extension}"


def _split_extension(s: str) -> tuple[str, str]:
    idx = len(s)
    while idx > 0 and "0" <= s[idx - 1] <= "9":
        idx -= 1
    extension = s[idx:]
    if not extension:
        return s, ""
    head = s[:idx].rstrip(" \t")
    for marker in _EXTENSION_MARKERS:
        m_len = len(marker)
        if len(head) > m_len:
            tail = head[-m_len:]
            if tail.isascii() and tail.lower() == marker:
                return head[:-m_len].rstrip(" \t,"), extension
    return s, ""


def _parse_tel_uri(s: str, raw: str) -> tuple[PhoneNumber, str]:
    number, sep, params = s.partition(";")
    if not number.startswith("+") or " " in number or "\t" in number:
        raise InvalidNumberError(f"phone: invalid tel URI {raw!r}")
    extension = ""
    seen: set[str] = set()
    has_params = bool(sep)
    while has_params:
        param, sep, params = params.partition(";")
        has_params = bool(sep)
        raw_name, _eq, value = param.partition("=")
        name = raw_name.lower()
        if not name or name in seen:
            raise InvalidNumberError(f"phone: invalid tel URI parameter in {raw!r}")
        seen.add(name)
        if name == "ext":
            if " " in value or "\t" in value:
                raise InvalidNumberError(f"phone: invalid tel URI extension in {raw!r}")
            digits = _extract_digits(value)
            if not digits or len(digits) > _MAX_EXTENSION_DIGITS:
                raise InvalidNumberError(f"phone: invalid tel URI extension in {raw!r}")
            extension = digits
        elif name == "phone-context" or name.startswith("m-"):
            raise InvalidNumberError(f"phone: unsupported tel URI parameter in {raw!r}")
    if "ext" in seen and "isub" in seen:
        raise InvalidNumberError(f"phone: both ext and isub in {raw!r}")
    return parse_e164(number), extension


def parse_with_extension(raw: str, default_country: str) -> tuple[PhoneNumber, str]:
    """Parse ``raw`` like :func:`parse`, also accepting extensions or RFC 3966 ``tel:`` URIs."""
    s = raw.strip()
    if len(s) >= 4 and s[:4].isascii() and s[:4].lower() == "tel:":
        return _parse_tel_uri(s[4:], raw)
    number, extension = _split_extension(s)
    if len(extension) > _MAX_EXTENSION_DIGITS:
        raise InvalidNumberError(f"phone: extension too long in {raw!r}")
    return parse(number, default_country), extension


__all__ = [
    "InvalidNumberError",
    "all",
    "by_country",
    "classify",
    "format_dialing",
    "format_e164",
    "format_international",
    "format_national",
    "format_rfc3966",
    "parse",
    "parse_e164",
    "parse_e164_candidates",
    "parse_with_extension",
    "validate_e164",
    "validate_national",
]
