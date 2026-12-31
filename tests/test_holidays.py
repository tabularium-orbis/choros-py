import datetime
import subprocess
import sys
import unittest

from choros import holidays


class HolidayTests(unittest.TestCase):
    def test_supported_calendars_and_metadata(self) -> None:
        # Minimums, so that data releases can add calendars but not drop them.
        self.assertGreaterEqual(len(holidays.supported_countries()), 47)
        self.assertGreaterEqual(len(holidays.supported_subdivisions()), 113)

        br = holidays.for_country(" br ")
        self.assertEqual((br.code, br.country, br.subdivision), ("BR", "BR", None))
        self.assertTrue(br.has_coverage(2026))
        self.assertFalse(br.has_coverage(1999))
        self.assertGreater(len(br.sources()), 0)
        self.assertEqual(holidays.for_country("DE-BY").coverage(), ())

        by = holidays.for_subdivision(" de-by ")
        self.assertEqual((by.code, by.country, by.subdivision), ("DE-BY", "DE", "DE-BY"))
        self.assertEqual(holidays.for_subdivision("DE").coverage(), ())

    def test_optional_days_and_between(self) -> None:
        br = holidays.for_country("BR")
        carnival = datetime.date(2026, 2, 16)
        entry = br.holiday_on(carnival)
        self.assertIsNotNone(entry)
        assert entry is not None
        self.assertEqual(entry.type, "optional")
        self.assertFalse(br.is_holiday(carnival))
        self.assertTrue(br.is_business_day(carnival))

        jan1 = datetime.date(2026, 1, 1)
        may1 = datetime.date(2026, 5, 1)
        entries = br.between(jan1, may1)
        self.assertTrue(any(h.date == carnival for h in entries))
        self.assertEqual(br.between(may1, jan1), entries)
        self.assertEqual(br.between(jan1, jan1), ())

        with self.assertRaises(holidays.NoCoverageError) as ctx:
            br.between(datetime.date(2025, 12, 31), jan1)
        self.assertEqual((ctx.exception.code, ctx.exception.year), ("BR", 2025))

    def test_datetime_inputs_and_convenience_functions(self) -> None:
        dt = datetime.datetime(2026, 1, 1, 15, 30)
        self.assertTrue(holidays.has_coverage("BR", 2026))
        self.assertTrue(holidays.is_holiday("BR", dt))
        self.assertIsNotNone(holidays.holiday_on("BR", dt))
        self.assertFalse(holidays.is_business_day("BR", dt))
        self.assertEqual(holidays.next_business_day("BR", dt), datetime.date(2026, 1, 2))
        self.assertGreater(holidays.business_days_between("BR", dt, datetime.date(2027, 1, 1)), 240)

    def test_holidays_load_on_first_use(self) -> None:
        script = """
import datetime, sys, choros
assert not [name for name in sys.modules if "holiday" in name]
assert choros.holidays.is_holiday("BR", datetime.date(2026, 1, 1))
"""
        subprocess.run([sys.executable, "-X", "utf8", "-c", script], check=True)


if __name__ == "__main__":
    unittest.main()
