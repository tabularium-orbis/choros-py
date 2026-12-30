"""Structured postal address metadata, validation, and formatting per country
sourced from Google Address Data Service (``libaddressinput``, CC BY 4.0).
"""

from __future__ import annotations

import functools
import re

from . import subdivision
from ._generated_address import (
    FORMATS,
    FORMATS_BY_COUNTRY,
    SUBDIVISION_BY_CODE,
    SUBDIVISIONS_BY_COUNTRY,
)
from ._models import AddressFormat, AddressInput, AddressIssue, AddressSubdivisionFormat
from ._text import code_key, fold_search

FIELD_NAME = "N"
FIELD_ORGANIZATION = "O"
FIELD_STREET = "A"
FIELD_DEPENDENT_LOCALITY = "D"
FIELD_CITY = "C"
FIELD_STATE = "S"
FIELD_POSTAL_CODE = "Z"
FIELD_SORTING_CODE = "X"

ISSUE_UNKNOWN_COUNTRY = "unknown_country"
ISSUE_MISSING_REQUIRED = "missing_required"
ISSUE_INVALID_POSTAL_CODE = "invalid_postal_code"
ISSUE_POSTAL_CODE_STATE_MISMATCH = "postal_code_state_mismatch"

_DEFAULT_TEMPLATE = "%N%n%O%n%A%n%C"

_VALID_FIELDS = frozenset(
    {
        FIELD_NAME,
        FIELD_ORGANIZATION,
        FIELD_STREET,
        FIELD_DEPENDENT_LOCALITY,
        FIELD_CITY,
        FIELD_STATE,
        FIELD_POSTAL_CODE,
        FIELD_SORTING_CODE,
    }
)


@functools.cache
def _compile_full(pattern: str) -> re.Pattern[str]:
    return re.compile(rf"\A(?:{pattern})\Z", re.ASCII)


@functools.cache
def _compile_prefix(pattern: str) -> re.Pattern[str]:
    return re.compile(rf"\A(?:{pattern})", re.ASCII)


def all() -> tuple[AddressFormat, ...]:
    """Return every country address format, sorted by country code."""
    return FORMATS


def by_country(country: str) -> AddressFormat | None:
    """Find the ``libaddressinput`` postal address format for ``country``."""
    return FORMATS_BY_COUNTRY.get(code_key(country))


def requires_field(country: str, field: str) -> bool:
    """Report whether ``field`` (e.g. ``"Z"`` or ``"S"``) is required for ``country``."""
    fmt = by_country(country)
    return fmt is not None and field in fmt.required


def subdivisions(country: str) -> tuple[AddressSubdivisionFormat, ...]:
    """Return ``libaddressinput`` subdivision postal metadata for ``country``."""
    fmt = by_country(country)
    if fmt is None:
        return ()
    return SUBDIVISIONS_BY_COUNTRY.get(fmt.country, ())


def by_subdivision(code: str) -> AddressSubdivisionFormat | None:
    """Find ``libaddressinput`` subdivision postal metadata by ISO 3166-2 code."""
    sub = subdivision.by_code(code)
    if sub is None:
        return None
    return SUBDIVISION_BY_CODE.get(sub.code)


def _lookup_subdivision(country: str, state: str) -> AddressSubdivisionFormat | None:
    entries = subdivisions(country)
    if not entries:
        return None
    trimmed = state.strip()
    if not trimmed:
        return None
    upper = trimmed.upper()
    for entry in entries:
        if entry.key == trimmed or entry.key.upper() == upper:
            return entry
        if entry.code is not None:
            if entry.code == upper:
                return entry
            if "-" in entry.code:
                _, suffix = entry.code.split("-", 1)
                if suffix == upper:
                    return entry
    folded = fold_search(trimmed)
    if not folded:
        return None
    for entry in entries:
        if entry.name is not None and fold_search(entry.name) == folded:
            return entry
        if entry.latin_name is not None and fold_search(entry.latin_name) == folded:
            return entry
    return None


def validate_postal_code(country: str, code: str) -> bool:
    """Validate ``code`` against ``country``'s postal code regex."""
    fmt = by_country(country)
    if fmt is None or fmt.postal_code_pattern is None:
        return False
    norm = code_key(code)
    if not norm:
        return False
    return _compile_full(fmt.postal_code_pattern).match(norm) is not None


def validate_subdivision_postal_code(country: str, state: str, code: str) -> bool:
    """Validate ``code`` against both ``country``'s postal regex and ``state``'s prefix."""
    fmt = by_country(country)
    if fmt is None or fmt.postal_code_pattern is None:
        return False
    norm = code_key(code)
    if not norm:
        return False
    if _compile_full(fmt.postal_code_pattern).match(norm) is None:
        return False
    sub = _lookup_subdivision(fmt.country, state)
    if sub is None or sub.postal_code_pattern is None:
        return True
    return _compile_prefix(sub.postal_code_pattern).match(norm) is not None


def _format_field(uppercase: tuple[str, ...], field: str, raw: str) -> str:
    trimmed = raw.strip()
    if not trimmed:
        return ""
    return trimmed.upper() if field in uppercase else trimmed


def _render_template_line(tmpl: str, values: dict[str, str], street_joined: str) -> str:
    out: list[str] = []
    seg_start = 0
    saw_token = False
    has_value = False
    last_had_value = False
    n = len(tmpl)
    i = 0
    while i < n:
        if tmpl[i] == "%" and i + 1 < n:
            pending = tmpl[seg_start:i]
            saw_token = True
            tok = tmpl[i + 1]
            val = street_joined if tok == FIELD_STREET else values.get(tok, "")
            if val:
                if has_value:
                    out.append(pending)
                else:
                    trimmed_lit = pending.lstrip(" ,-")
                    if trimmed_lit:
                        out.append(trimmed_lit)
                out.append(val)
                has_value = True
                last_had_value = True
            else:
                last_had_value = False
            i += 2
            seg_start = i
            continue
        i += 1
    if not saw_token:
        return tmpl.strip()
    if not has_value:
        return ""
    trailing = tmpl[seg_start:]
    if last_had_value and trailing:
        out.append(trailing)
    return "".join(out).strip()


def _render_with_template(
    tmpl: str, uppercase: tuple[str, ...], inp: AddressInput
) -> tuple[str, ...]:
    street_lines = [
        formatted
        for line in inp.street_lines
        if (formatted := _format_field(uppercase, FIELD_STREET, line))
    ]
    values = {
        FIELD_NAME: _format_field(uppercase, FIELD_NAME, inp.name),
        FIELD_ORGANIZATION: _format_field(uppercase, FIELD_ORGANIZATION, inp.organization),
        FIELD_DEPENDENT_LOCALITY: _format_field(
            uppercase, FIELD_DEPENDENT_LOCALITY, inp.dependent_locality
        ),
        FIELD_CITY: _format_field(uppercase, FIELD_CITY, inp.city),
        FIELD_STATE: _format_field(uppercase, FIELD_STATE, inp.state),
        FIELD_POSTAL_CODE: _format_field(uppercase, FIELD_POSTAL_CODE, inp.postal_code),
        FIELD_SORTING_CODE: _format_field(uppercase, FIELD_SORTING_CODE, inp.sorting_code),
    }
    if not street_lines and not any(values.values()):
        return ()

    street_joined = ", ".join(street_lines)
    out: list[str] = []
    for raw_line in tmpl.split("%n"):
        if raw_line == "%A":
            out.extend(street_lines)
            continue
        rendered = _render_template_line(raw_line, values, street_joined)
        if rendered:
            out.append(rendered)
    return tuple(out)


def render(country: str, inp: AddressInput) -> tuple[str, ...]:
    """Format ``inp`` into display lines using ``country``'s ``libaddressinput`` template."""
    fmt = by_country(country)
    if fmt is None:
        return _render_with_template(_DEFAULT_TEMPLATE, (), inp)
    return _render_with_template(fmt.template, fmt.uppercase, inp)


def render_latin(country: str, inp: AddressInput) -> tuple[str, ...]:
    """Format ``inp`` using ``country``'s Latin/romanized template (``lfmt``) when defined."""
    fmt = by_country(country)
    if fmt is None:
        return _render_with_template(_DEFAULT_TEMPLATE, (), inp)
    tmpl = fmt.latin_template if fmt.latin_template is not None else fmt.template
    return _render_with_template(tmpl, fmt.uppercase, inp)


def _input_field_value(inp: AddressInput, field: str) -> str:
    if field == FIELD_NAME:
        return inp.name
    if field == FIELD_ORGANIZATION:
        return inp.organization
    if field == FIELD_DEPENDENT_LOCALITY:
        return inp.dependent_locality
    if field == FIELD_CITY:
        return inp.city
    if field == FIELD_STATE:
        return inp.state
    if field == FIELD_POSTAL_CODE:
        return inp.postal_code
    if field == FIELD_SORTING_CODE:
        return inp.sorting_code
    return ""


def validate(country: str, inp: AddressInput) -> tuple[AddressIssue, ...]:
    """Validate ``inp`` against ``country``'s required fields and postal code rules."""
    fmt = by_country(country)
    if fmt is None:
        return (AddressIssue(field=None, code=ISSUE_UNKNOWN_COUNTRY),)
    issues: list[AddressIssue] = []
    for field in fmt.required:
        if field == FIELD_STREET:
            present = any(line.strip() for line in inp.street_lines)
        elif field in _VALID_FIELDS:
            present = bool(_input_field_value(inp, field).strip())
        else:
            present = False
        if not present:
            issues.append(AddressIssue(field=field, code=ISSUE_MISSING_REQUIRED))
    if fmt.postal_code_pattern is not None and inp.postal_code.strip():
        if not validate_postal_code(fmt.country, inp.postal_code):
            issues.append(AddressIssue(field=FIELD_POSTAL_CODE, code=ISSUE_INVALID_POSTAL_CODE))
        elif inp.state.strip() and not validate_subdivision_postal_code(
            fmt.country, inp.state, inp.postal_code
        ):
            issues.append(
                AddressIssue(field=FIELD_POSTAL_CODE, code=ISSUE_POSTAL_CODE_STATE_MISMATCH)
            )
    return tuple(issues)


__all__ = [
    "FIELD_CITY",
    "FIELD_DEPENDENT_LOCALITY",
    "FIELD_NAME",
    "FIELD_ORGANIZATION",
    "FIELD_POSTAL_CODE",
    "FIELD_SORTING_CODE",
    "FIELD_STATE",
    "FIELD_STREET",
    "ISSUE_INVALID_POSTAL_CODE",
    "ISSUE_MISSING_REQUIRED",
    "ISSUE_POSTAL_CODE_STATE_MISMATCH",
    "ISSUE_UNKNOWN_COUNTRY",
    "all",
    "by_country",
    "by_subdivision",
    "render",
    "render_latin",
    "requires_field",
    "subdivisions",
    "validate",
    "validate_postal_code",
    "validate_subdivision_postal_code",
]
