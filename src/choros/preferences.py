"""Unicode CLDR regional defaults and weekend-based business-day arithmetic."""

from __future__ import annotations

import datetime
from collections.abc import Callable

from ._generated_preferences import BY_COUNTRY, PREFERENCES
from ._models import Preferences
from ._text import code_key

_WEEKDAYS: dict[str, int] = {
    "monday": 0,
    "tuesday": 1,
    "wednesday": 2,
    "thursday": 3,
    "friday": 4,
    "saturday": 5,
    "sunday": 6,
}


def all() -> tuple[Preferences, ...]:
    """Return all country regional preferences, sorted by country code."""
    return PREFERENCES


def by_country(country: str) -> Preferences | None:
    """Find CLDR regional preferences for ``country``."""
    return BY_COUNTRY.get(code_key(country))


def _as_date(value: datetime.date) -> datetime.date:
    if isinstance(value, datetime.datetime):
        return value.date()
    return value


def _weekend_range(country: str) -> tuple[int, int]:
    entry = by_country(country)
    if entry is None:
        return 5, 2  # Saturday, Sunday
    start = _WEEKDAYS[entry.weekend_start]
    end = _WEEKDAYS[entry.weekend_end]
    length = (end - start) % 7 + 1
    return start, length


def _weekday_is_weekend(start: int, length: int, weekday: int) -> bool:
    return (weekday - start) % 7 < length


def is_weekend(country: str, day: datetime.date) -> bool:
    """Report whether ``day`` falls on ``country``'s CLDR weekend.

    Unknown countries fall back to Saturday and Sunday.
    """
    start, length = _weekend_range(country)
    return _weekday_is_weekend(start, length, _as_date(day).weekday())


def is_business_day(country: str, day: datetime.date) -> bool:
    """Report whether ``day`` falls outside ``country``'s CLDR weekend."""
    return not is_weekend(country, day)


def next_business_day(country: str, day: datetime.date) -> datetime.date:
    """Return the first business day strictly after ``day``."""
    return add_business_days(country, day, 1)


def add_business_days(country: str, day: datetime.date, n: int) -> datetime.date:
    """Move ``n`` working days forward or backward from ``day``, excluding ``day``."""
    cur = _as_date(day)
    if n == 0:
        return cur
    start, length = _weekend_range(country)
    step = 1 if n > 0 else -1
    work = 7 - length
    # Truncate toward zero to match Go's integer division semantics.
    weeks = int((n - step) / work)
    remaining = n - weeks * work
    days = weeks * 7
    wd = cur.weekday()
    while remaining != 0:
        days += step
        wd = (wd + step) % 7
        if not _weekday_is_weekend(start, length, wd):
            remaining -= step
    return cur + datetime.timedelta(days=days)


def add_business_days_fn(
    country: str,
    day: datetime.date,
    n: int,
    is_holiday: Callable[[datetime.date], bool] | None,
) -> datetime.date | None:
    """Move ``n`` working days, skipping weekends and dates matching ``is_holiday``.

    Returns ``None`` after 3,660 consecutive rejected working days.
    """
    cur = _as_date(day)
    if is_holiday is None or n == 0:
        return add_business_days(country, cur, n)
    step = 1 if n > 0 else -1
    rejected = 0
    while n != 0:
        cur = add_business_days(country, cur, step)
        if is_holiday(cur):
            rejected += 1
            if rejected == 3660:
                return None
            continue
        rejected = 0
        n -= step
    return cur


def business_days_between(
    country: str,
    start: datetime.date,
    end: datetime.date,
) -> int:
    """Count non-weekend dates from ``start`` (inclusive) to ``end`` (exclusive)."""
    a, b = _as_date(start), _as_date(end)
    sign = 1
    if b < a:
        a, b, sign = b, a, -1
    days = (b - a).days
    wk_start, length = _weekend_range(country)
    total = (days // 7) * (7 - length)
    start_wd = a.weekday()
    for offset in range(days % 7):
        if not _weekday_is_weekend(wk_start, length, (start_wd + offset) % 7):
            total += 1
    return sign * total


__all__ = [
    "add_business_days",
    "add_business_days_fn",
    "all",
    "business_days_between",
    "by_country",
    "is_business_day",
    "is_weekend",
    "next_business_day",
]
