"""Run every test case of the data export, which record the results of the Go library."""

import datetime
import json
import unittest
from pathlib import Path
from typing import Any

from choros import (
    Coordinates,
    country,
    currency,
    group,
    holidays,
    locale,
    names,
    search,
    subdivision,
    timezone,
)

CASES = Path(__file__).resolve().parent.parent / "data" / "conformance.json"
MODULES = {"country": country, "currency": currency, "subdivision": subdivision}
CODES = {"country": "alpha2", "currency": "code", "subdivision": "code"}


def _call_holiday(function: str, args: list[Any]) -> tuple[Any, str | None]:
    cal = holidays.calendar(str(args[0]))
    try:
        if function == "coverage":
            return list(cal.coverage()), None
        if function == "is_holiday":
            return cal.is_holiday(datetime.date.fromisoformat(args[1])), None
        if function == "is_business_day":
            return cal.is_business_day(datetime.date.fromisoformat(args[1])), None
        if function == "business_days_between":
            return (
                cal.business_days_between(
                    datetime.date.fromisoformat(args[1]),
                    datetime.date.fromisoformat(args[2]),
                ),
                None,
            )
        if function == "add_business_days":
            result = cal.add_business_days(datetime.date.fromisoformat(args[1]), int(args[2]))
            return result.isoformat(), None
        if function == "next_holiday":
            return cal.next_holiday(datetime.date.fromisoformat(args[1])).date.isoformat(), None
    except holidays.NoCoverageError:
        return None, "no_coverage"
    raise AssertionError(f"unhandled holiday function {function}")


def _call_timezone(function: str, args: list[Any]) -> Any:
    if function == "by_id":
        z = timezone.by_id(str(args[0]))
        return z.id if z is not None else None
    if function == "canonical":
        return timezone.canonical(str(args[0]))
    if function == "resolve":
        z = timezone.resolve(str(args[0]))
        return z.id if z is not None else None
    if function == "is_alias":
        return timezone.is_alias(str(args[0]))
    if function == "aliases":
        return list(timezone.aliases(str(args[0])))
    if function == "countries_for":
        return list(timezone.countries_for(str(args[0])))
    if function == "by_country":
        return [z.id for z in timezone.by_country(str(args[0]))]
    if function == "from_windows":
        territory = str(args[1]) if len(args) > 1 else None
        return timezone.from_windows(str(args[0]), territory)
    if function == "to_windows":
        return timezone.to_windows(str(args[0]))
    if function == "nearest":
        res = timezone.nearest(Coordinates(latitude=float(args[0]), longitude=float(args[1])))
        return res[0].id if res is not None else None
    raise AssertionError(f"unhandled timezone function {function}")


def _call_group(function: str, args: list[Any]) -> Any:
    if function == "by_code":
        g = group.by_code(str(args[0]))
        return g.code if g is not None else None
    if function == "members":
        return list(group.members(str(args[0])))
    if function == "is_member":
        return group.is_member(str(args[0]), str(args[1]))
    if function == "by_country":
        return [g.code for g in group.by_country(str(args[0]))]
    if function == "by_category":
        return [g.code for g in group.by_category(str(args[0]))]
    raise AssertionError(f"unhandled group function {function}")


def _call_locale(function: str, args: list[Any]) -> tuple[Any, str | None]:
    if function == "by_language":
        lang = locale.by_language(str(args[0]))
        return (lang.code if lang is not None else None), None
    if function == "by_script":
        sc = locale.by_script(str(args[0]))
        return (sc.code if sc is not None else None), None
    if function == "likely_script":
        sc = locale.likely_script(str(args[0]))
        return (sc.code if sc is not None else None), None
    if function == "by_country":
        return [lang.code for lang in locale.by_country(str(args[0]))], None
    if function == "spoken_in":
        return [entry.language for entry in locale.spoken_in(str(args[0]))], None
    if function == "official_in":
        return [lang.code for lang in locale.official_in(str(args[0]))], None
    if function == "parse_bcp47":
        try:
            return str(locale.parse_bcp47(str(args[0]))), None
        except locale.InvalidTagError:
            return None, "invalid_tag"
    if function == "maximize":
        return str(locale.parse_bcp47(str(args[0])).maximize()), None
    if function == "minimize":
        return str(locale.parse_bcp47(str(args[0])).minimize()), None
    if function == "script_direction":
        return locale.parse_bcp47(str(args[0])).script_direction(), None
    if function == "match_accept_language":
        supported = [locale.parse_bcp47(str(tag)) for tag in args[1]]
        matched = locale.match_accept_language(str(args[0]), supported)
        return (str(matched) if matched is not None else None), None
    raise AssertionError(f"unhandled locale function {function}")


class ConformanceTest(unittest.TestCase):
    def test_lookups_and_holidays_match_the_go_library(self) -> None:
        checked = 0
        for case in json.loads(CASES.read_text(encoding="utf-8")):
            module, function = case["function"].split(".")
            with self.subTest(function=case["function"], args=case["args"]):
                if module == "holidays":
                    got, got_error = _call_holiday(function, case["args"])
                    want_error = case.get("error")
                    self.assertEqual(got_error, want_error)
                    if want_error is None:
                        self.assertEqual(got, case["want"])
                elif module == "timezone":
                    self.assertEqual(_call_timezone(function, case["args"]), case["want"])
                elif module == "group":
                    self.assertEqual(_call_group(function, case["args"]), case["want"])
                elif module == "locale":
                    got, got_error = _call_locale(function, case["args"])
                    want_error = case.get("error")
                    self.assertEqual(got_error, want_error)
                    if want_error is None:
                        self.assertEqual(got, case["want"])
                elif module == "names":
                    got = getattr(names, function)(*case["args"])
                    self.assertEqual(got, case["want"])
                elif module == "search":
                    records = getattr(search, function)(*case["args"])
                    attr = {
                        "countries": "alpha2",
                        "currencies": "code",
                        "timezones": "id",
                        "languages": "code",
                        "scripts": "code",
                        "groups": "code",
                    }[function]
                    self.assertEqual([getattr(r, attr) for r in records], case["want"])
                else:
                    got = getattr(MODULES[module], function)(*case["args"])
                    if isinstance(got, tuple):
                        got = [getattr(record, CODES[module]) for record in got]
                    elif got is not None:
                        got = getattr(got, CODES[module])
                    self.assertEqual(got, case["want"])
            checked += 1
        self.assertGreater(checked, 3000)


if __name__ == "__main__":
    unittest.main()
