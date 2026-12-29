"""Run the test cases of the data export, which record the results of the Go library."""

import json
import unittest
from pathlib import Path

from choros import country, currency, subdivision

CASES = Path(__file__).resolve().parent.parent / "data" / "conformance.json"
MODULES = {"country": country, "currency": currency, "subdivision": subdivision}
CODES = {"country": "alpha2", "currency": "code", "subdivision": "code"}


class ConformanceTest(unittest.TestCase):
    def test_lookups_match_the_go_library(self) -> None:
        checked = 0
        for case in json.loads(CASES.read_text(encoding="utf-8")):
            module, function = case["function"].split(".")
            # This package has no holiday calendars yet.
            if module == "holidays":
                continue
            with self.subTest(function=case["function"], args=case["args"]):
                got = getattr(MODULES[module], function)(*case["args"])
                if isinstance(got, tuple):
                    got = [getattr(record, CODES[module]) for record in got]
                elif got is not None:
                    got = getattr(got, CODES[module])
                self.assertEqual(got, case["want"])
            checked += 1
        self.assertGreater(checked, 800)


if __name__ == "__main__":
    unittest.main()
