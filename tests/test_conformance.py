"""Run every test case of the data export, which record the results of the Go library."""

import datetime
import json
import unittest
from pathlib import Path
from typing import Any

from choros import country, currency, holidays, subdivision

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
                else:
                    got = getattr(MODULES[module], function)(*case["args"])
                    if isinstance(got, tuple):
                        got = [getattr(record, CODES[module]) for record in got]
                    elif got is not None:
                        got = getattr(got, CODES[module])
                    self.assertEqual(got, case["want"])
            checked += 1
        self.assertGreater(checked, 2900)


if __name__ == "__main__":
    unittest.main()
