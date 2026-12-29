"""Offline holiday calendars and business-day calculations.

Use :func:`for_country` or :func:`for_subdivision` to obtain a :class:`Calendar`.
Check :meth:`Calendar.has_coverage` before interpreting a ``False`` result from
:meth:`Calendar.is_holiday`. Business-day calculations and
:meth:`Calendar.next_holiday` raise :class:`NoCoverageError` whenever a required
calendar or year has no data.
"""

from __future__ import annotations

import datetime

from ._generated_holidays import CALENDARS, SUPPORTED_COUNTRIES, SUPPORTED_SUBDIVISIONS
from ._models import Holiday, HolidaySource
from ._text import code_key

_ONE_DAY = datetime.timedelta(days=1)


class NoCoverageError(LookupError):
    """Raised when a holiday calendar or required year has no bundled data."""

    def __init__(self, code: str, year: int) -> None:
        self.code = code
        self.year = year
        if code:
            message = f"holidays: no calendar coverage for {code} in {year}"
        else:
            message = f"holidays: no calendar coverage in {year}"
        super().__init__(message)


def _as_date(value: datetime.date) -> datetime.date:
    if isinstance(value, datetime.datetime):
        return value.date()
    return value


def _is_weekend(mask: int, day: datetime.date) -> bool:
    return bool(mask & (1 << day.weekday()))


def _count_non_weekend_days(mask: int, start: datetime.date, end: datetime.date) -> int:
    total = (end - start).days
    full_weeks, rem = divmod(total, 7)
    workdays_per_week = 7 - (mask & 0x7F).bit_count()
    count = full_weeks * workdays_per_week
    start_wd = start.weekday()
    for offset in range(rem):
        if not (mask & (1 << ((start_wd + offset) % 7))):
            count += 1
    return count


class Calendar:
    """A national (ISO 3166-1) or regional (ISO 3166-2) holiday calendar handle."""

    __slots__ = ("_code", "_data")

    def __init__(self, code: str) -> None:
        key = code_key(code)
        data = CALENDARS.get(key)
        self._code = key if data is not None else ""
        self._data = data

    def __repr__(self) -> str:
        return f"Calendar({self._code!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Calendar):
            return NotImplemented
        return self._code == other._code

    @property
    def code(self) -> str:
        """Canonical ISO 3166-1 or ISO 3166-2 identifier, or ``""`` when unrecognized."""
        return self._code

    @property
    def country(self) -> str:
        """Parent ISO 3166-1 alpha-2 country code, or ``""`` when unrecognized."""
        return self._data[0] if self._data is not None else ""

    @property
    def subdivision(self) -> str | None:
        """ISO 3166-2 subdivision code for a regional calendar, or ``None``."""
        return self._data[1] if self._data is not None else None

    def coverage(self) -> tuple[int, ...]:
        """Return covered calendar years in ascending order."""
        if self._data is None:
            return ()
        return tuple(self._data[4].keys())

    def has_coverage(self, year: int) -> bool:
        """Report whether this calendar has data for *year*."""
        return self._data is not None and year in self._data[4]

    def sources(self) -> tuple[HolidaySource, ...]:
        """Return official sources referenced across all covered years, sorted by URL."""
        return self._data[3] if self._data is not None else ()

    def holidays(self, year: int) -> tuple[Holiday, ...]:
        """Return all entries for *year* in date order, including optional days."""
        if self._data is None:
            return ()
        return self._data[4].get(year, ())

    def holiday_on(self, day: datetime.date) -> Holiday | None:
        """Return the calendar entry on *day* (including optional days), or ``None``."""
        d = _as_date(day)
        for entry in self.holidays(d.year):
            if entry.date == d:
                return entry
        return None

    def is_holiday(self, day: datetime.date) -> bool:
        """Report whether *day* is a non-optional holiday in this calendar."""
        d = _as_date(day)
        for entry in self.holidays(d.year):
            if entry.date == d and entry.type != "optional":
                return True
        return False

    def _require_year(self, year: int) -> tuple[int, tuple[Holiday, ...]]:
        if self._data is None:
            raise NoCoverageError("", year)
        entries = self._data[4].get(year)
        if entries is None:
            raise NoCoverageError(self._code, year)
        return self._data[2], entries

    def next_holiday(self, day: datetime.date) -> Holiday:
        """Return the first non-optional holiday strictly after *day*.

        Raises :class:`NoCoverageError` when it reaches a year without data.
        """
        d = _as_date(day)
        year = d.year
        while True:
            _, entries = self._require_year(year)
            for entry in entries:
                if entry.type != "optional" and entry.date > d:
                    return entry
            year += 1

    def between(self, start: datetime.date, end: datetime.date) -> tuple[Holiday, ...]:
        """Return entries in ``[start, end)`` in date order, including optional days."""
        a, b = _as_date(start), _as_date(end)
        if b < a:
            a, b = b, a
        last_year = a.year if a == b else (b - _ONE_DAY).year
        year_lists = [self._require_year(year)[1] for year in range(a.year, last_year + 1)]
        if a == b:
            return ()
        return tuple(entry for entries in year_lists for entry in entries if a <= entry.date < b)

    def is_business_day(self, day: datetime.date) -> bool:
        """Report whether *day* is a working day (neither weekend nor non-optional holiday)."""
        d = _as_date(day)
        mask, entries = self._require_year(d.year)
        if _is_weekend(mask, d):
            return False
        return not any(entry.date == d and entry.type != "optional" for entry in entries)

    def next_business_day(self, day: datetime.date) -> datetime.date:
        """Return the first working day strictly after *day*."""
        return self.add_business_days(day, 1)

    def add_business_days(self, day: datetime.date, days: int) -> datetime.date:
        """Move *days* working days from *day*, excluding *day*."""
        d = _as_date(day)
        mask, _ = self._require_year(d.year)
        if days == 0:
            return d
        step = 1 if days > 0 else -1
        delta = _ONE_DAY if step > 0 else -_ONE_DAY
        remaining = days
        while remaining != 0:
            while True:
                d = d + delta
                if not _is_weekend(mask, d):
                    break
            _, entries = self._require_year(d.year)
            if not any(entry.date == d and entry.type != "optional" for entry in entries):
                remaining -= step
        return d

    def business_days_between(self, start: datetime.date, end: datetime.date) -> int:
        """Count working days in ``[start, end)``. Reversing the dates negates the count."""
        a, b = _as_date(start), _as_date(end)
        if a == b:
            self._require_year(a.year)
            return 0
        sign = 1
        if b < a:
            a, b, sign = b, a, -1
        last_year = (b - _ONE_DAY).year
        excluded = 0
        mask = 0
        for year in range(a.year, last_year + 1):
            mask, entries = self._require_year(year)
            prev_date: datetime.date | None = None
            for entry in entries:
                if entry.type == "optional" or entry.date == prev_date:
                    continue
                prev_date = entry.date
                if a <= entry.date < b and not _is_weekend(mask, entry.date):
                    excluded += 1
        return sign * (_count_non_weekend_days(mask, a, b) - excluded)


def for_country(country: str) -> Calendar:
    """Return the national holiday calendar for an ISO 3166-1 alpha-2 country code."""
    code = country.strip()
    if "-" in code:
        return Calendar("")
    return Calendar(code)


def for_subdivision(code: str) -> Calendar:
    """Return the regional holiday calendar for an ISO 3166-2 subdivision code."""
    trimmed = code.strip()
    if "-" not in trimmed:
        return Calendar("")
    return Calendar(trimmed)


def calendar(code: str) -> Calendar:
    """Return the calendar for either a country (``"BR"``) or subdivision (``"DE-BY"``) code."""
    return Calendar(code)


def supported_countries() -> tuple[str, ...]:
    """Return all ISO 3166-1 alpha-2 country codes with national holiday coverage."""
    return SUPPORTED_COUNTRIES


def supported_subdivisions() -> tuple[str, ...]:
    """Return all ISO 3166-2 subdivision codes with regional holiday coverage."""
    return SUPPORTED_SUBDIVISIONS


def coverage(country: str) -> tuple[int, ...]:
    """Return covered years for *country*'s national calendar."""
    return for_country(country).coverage()


def has_coverage(country: str, year: int) -> bool:
    """Report whether *country*'s national calendar covers *year*."""
    return for_country(country).has_coverage(year)


def by_country(country: str, year: int) -> tuple[Holiday, ...]:
    """Return all entries for *country*'s national calendar in *year*."""
    return for_country(country).holidays(year)


def holiday_on(country: str, day: datetime.date) -> Holiday | None:
    """Return the national holiday entry on *day*, including optional days."""
    return for_country(country).holiday_on(day)


def is_holiday(country: str, day: datetime.date) -> bool:
    """Report whether *day* is a non-optional national holiday in *country*."""
    return for_country(country).is_holiday(day)


def next_holiday(country: str, day: datetime.date) -> Holiday:
    """Return the first non-optional national holiday strictly after *day*."""
    return for_country(country).next_holiday(day)


def between(country: str, start: datetime.date, end: datetime.date) -> tuple[Holiday, ...]:
    """Return national holiday entries in ``[start, end)`` for *country*."""
    return for_country(country).between(start, end)


def is_business_day(country: str, day: datetime.date) -> bool:
    """Report whether *day* is a working day under *country*'s national calendar."""
    return for_country(country).is_business_day(day)


def next_business_day(country: str, day: datetime.date) -> datetime.date:
    """Return the first working day strictly after *day* under *country*'s national calendar."""
    return for_country(country).next_business_day(day)


def add_business_days(country: str, day: datetime.date, days: int) -> datetime.date:
    """Move *days* working days from *day* under *country*'s national calendar."""
    return for_country(country).add_business_days(day, days)


def business_days_between(country: str, start: datetime.date, end: datetime.date) -> int:
    """Count working days in ``[start, end)`` under *country*'s national calendar."""
    return for_country(country).business_days_between(start, end)


__all__ = [
    "Calendar",
    "Holiday",
    "HolidaySource",
    "NoCoverageError",
    "add_business_days",
    "between",
    "business_days_between",
    "by_country",
    "calendar",
    "coverage",
    "for_country",
    "for_subdivision",
    "has_coverage",
    "holiday_on",
    "is_business_day",
    "is_holiday",
    "next_business_day",
    "next_holiday",
    "supported_countries",
    "supported_subdivisions",
]
