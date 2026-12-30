"""Unit tests for geo, historic, preferences, and travel modules."""

import datetime
import subprocess
import sys
import unittest

import choros
from choros import Coordinates, geo, historic, preferences, travel


class GeoHistoricPreferencesTravelTest(unittest.TestCase):
    def test_lazy_imports_stay_unloaded_on_top_level_import(self) -> None:
        script = (
            "import sys, choros; "
            "loaded = [m for m in ('choros.geo', 'choros.historic', "
            "'choros.preferences', 'choros.travel') if m in sys.modules]; "
            "assert not loaded, loaded"
        )
        subprocess.run([sys.executable, "-c", script], check=True)

    def test_geo_helpers(self) -> None:
        self.assertEqual(len(geo.neighbors("br")), 10)
        self.assertEqual(len(geo.neighbor_countries("US")), 2)
        self.assertTrue(geo.shares_border("BR", "AR"))
        self.assertFalse(geo.shares_border("BR", "CL"))
        self.assertTrue(geo.is_landlocked("XK"))
        self.assertFalse(geo.has_land_borders("JP"))
        self.assertIsNone(geo.distance_km("BV", "US"))
        self.assertIsNone(geo.nearest(Coordinates(latitude=float("nan"), longitude=0.0)))
        res = geo.nearest(Coordinates(latitude=35.6762, longitude=139.6503))
        self.assertIsNotNone(res)
        assert res is not None
        self.assertEqual(res[0].alpha2, "JP")

    def test_historic_helpers(self) -> None:
        self.assertGreater(len(historic.all()), 25)
        suhh = historic.by_code("suhh")
        self.assertIsNotNone(suhh)
        assert suhh is not None
        self.assertEqual(suhh.code, "SUHH")
        self.assertEqual([h.code for h in historic.by_former_alpha2("cs")], ["CSHH", "CSXX"])
        self.assertEqual([h.code for h in historic.by_successor("rs")], ["CSXX", "YUCS"])

    def test_preferences_helpers(self) -> None:
        br = preferences.by_country("br")
        self.assertIsNotNone(br)
        assert br is not None
        self.assertEqual(br.measurement_system, "metric")
        self.assertEqual(br.first_day_of_week, "sunday")
        mon = datetime.date(2025, 1, 6)
        prev = preferences.add_business_days_fn("US", mon, -2, lambda d: d.day == 3)
        self.assertEqual(prev, datetime.date(2025, 1, 1))
        self.assertIsNone(preferences.add_business_days_fn("US", mon, 1, lambda _d: True))
        # datetime inputs are accepted as civil dates
        self.assertTrue(preferences.is_weekend("SA", datetime.datetime(2024, 3, 1, 14, 30)))

    def test_travel_helpers_and_all_emergency_numbers(self) -> None:
        self.assertGreater(len(travel.all()), 230)
        for info in travel.all():
            for num in info.emergency_numbers:
                self.assertTrue(
                    travel.is_emergency_number(info.country, num),
                    f"{info.country}: {num!r} failed {info.emergency_pattern!r}",
                )
        for cc, num in (("ET", "91"), ("ET", "911"), ("LT", "01"), ("PK", "1122")):
            self.assertTrue(travel.is_emergency_number(cc, num))
        self.assertEqual(len(travel.electrical_supplies("BR")), 2)
        self.assertIn("Brasil", travel.plug_description("N", "pt-BR") or "")
        self.assertIsNone(travel.plug_description("J", "fr"))
        self.assertEqual(choros.travel.plug_usages("BR")[1].status, "mandatory")


if __name__ == "__main__":
    unittest.main()
