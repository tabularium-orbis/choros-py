import datetime
import subprocess
import sys
import unittest
from unittest import mock

from choros import MakeupWorkday, holidays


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

    def test_makeup_workdays(self) -> None:
        # Saturday January 10, 2026, set here so the test does not depend on the bundled data.
        saturday = datetime.date(2026, 1, 10)
        friday, sunday = datetime.date(2026, 1, 9), datetime.date(2026, 1, 11)
        monday = datetime.date(2026, 1, 12)
        entry = MakeupWorkday(saturday, "HU", None, "note", "https://example.org", "confirmed")
        hu = holidays.for_country("HU")
        with mock.patch.dict(holidays.MAKEUP_WORKDAYS, clear=True):
            self.assertEqual(hu.makeup_workdays(2026), ())
            self.assertFalse(hu.is_business_day(saturday))
            weekdays = hu.business_days_between(friday, monday)
        self.assertEqual(weekdays, 1)
        with mock.patch.dict(holidays.MAKEUP_WORKDAYS, {"HU": (entry,)}, clear=True):
            self.assertEqual(hu.makeup_workdays(2026), (entry,))
            self.assertEqual(holidays.makeup_workdays("hu", 2026), (entry,))
            self.assertEqual(hu.makeup_workdays(2027), ())
            self.assertEqual(hu.makeup_workdays(1900), ())
            self.assertTrue(hu.is_makeup_workday(saturday))
            self.assertTrue(hu.is_makeup_workday(datetime.datetime(2026, 1, 10, 23, 59)))
            self.assertTrue(holidays.is_makeup_workday("HU", saturday))
            self.assertFalse(hu.is_makeup_workday(sunday))
            self.assertFalse(hu.is_holiday(saturday))
            self.assertTrue(hu.is_business_day(saturday))
            self.assertFalse(hu.is_business_day(sunday))
            self.assertEqual(hu.next_business_day(friday), saturday)
            self.assertEqual(hu.next_business_day(saturday), monday)
            self.assertEqual(hu.add_business_days(monday, -1), saturday)
            self.assertEqual(hu.add_business_days(monday, -2), friday)
            self.assertEqual(hu.business_days_between(friday, monday), 2)
            self.assertEqual(hu.business_days_between(monday, friday), -2)
            self.assertEqual(hu.business_days_between(friday, saturday), 1)
            # Other calendars keep their weekends.
            self.assertFalse(holidays.is_business_day("BR", saturday))
        self.assertEqual(holidays.calendar("ZZ").makeup_workdays(2026), ())
        self.assertFalse(holidays.calendar("ZZ").is_makeup_workday(saturday))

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
