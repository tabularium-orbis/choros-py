"""Unit tests for choros.timezone."""

import math
import subprocess
import sys
import unittest
import zoneinfo
from pathlib import Path

from choros import Coordinates, Zone, timezone


class TimezoneTest(unittest.TestCase):
    def test_lazy_import(self) -> None:
        src = str(Path(__file__).resolve().parent.parent / "src")
        code = (
            f"import sys; sys.path.insert(0, {src!r}); import choros; "
            "assert 'choros.timezone' not in sys.modules; "
            "assert choros.timezone.by_id('America/Sao_Paulo') is not None; "
            "assert 'choros.timezone' in sys.modules"
        )
        proc = subprocess.run(
            [sys.executable, "-c", code],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0)

    def test_canonical_and_alias_lookups(self) -> None:
        sp = timezone.by_id("America/Sao_Paulo")
        self.assertIsInstance(sp, Zone)
        assert sp is not None
        self.assertEqual(sp.id, "America/Sao_Paulo")
        self.assertIn("BR", sp.countries)
        self.assertEqual(sp.windows, "E. South America Standard Time")

        self.assertTrue(timezone.is_valid("America/Sao_Paulo"))
        self.assertTrue(timezone.is_valid("UTC"))
        self.assertTrue(timezone.is_valid("Etc/UTC"))
        self.assertFalse(timezone.is_valid("america/sao_paulo"))
        self.assertFalse(timezone.is_valid("Asia/Calcutta"))

        self.assertIsNone(timezone.by_id("UTC"))
        self.assertIsNone(timezone.by_id("Asia/Calcutta"))
        self.assertTrue(timezone.is_alias("Asia/Calcutta"))
        self.assertFalse(timezone.is_alias("Asia/Kolkata"))
        self.assertEqual(timezone.canonical("us/eastern"), "America/New_York")
        resolved = timezone.resolve("Asia/Calcutta")
        assert resolved is not None
        self.assertEqual(resolved.id, "Asia/Kolkata")
        self.assertIn("Brazil/East", timezone.aliases("America/Sao_Paulo"))

    def test_country_and_windows_mappings(self) -> None:
        br = timezone.by_country("br")
        self.assertGreaterEqual(len(br), 10)
        xk = timezone.by_country("XK")
        self.assertEqual([z.id for z in xk], ["Europe/Belgrade"])
        self.assertIn("CH", timezone.countries_for("Europe/Zurich"))

        self.assertEqual(timezone.from_windows("Eastern Standard Time"), "America/New_York")
        self.assertEqual(timezone.from_windows("Eastern Standard Time", "CA"), "America/Toronto")
        self.assertEqual(timezone.from_windows("UTC"), "Etc/UTC")
        self.assertEqual(timezone.to_windows("Asia/Calcutta"), "India Standard Time")
        self.assertEqual(timezone.to_windows("etc/utc"), "UTC")

    def test_to_zoneinfo(self) -> None:
        sp = timezone.by_id("America/Sao_Paulo")
        assert sp is not None
        try:
            zi = sp.to_zoneinfo()
        except zoneinfo.ZoneInfoNotFoundError:
            self.skipTest("system IANA tzdata unavailable (install tzdata on Windows)")
        self.assertEqual(zi.key, "America/Sao_Paulo")

    def test_nearest_and_distance(self) -> None:
        sp = Coordinates(latitude=-23.5505, longitude=-46.6333)
        res = timezone.nearest(sp)
        assert res is not None
        zone, dist = res
        self.assertEqual(zone.id, "America/Sao_Paulo")
        self.assertLess(dist, 20.0)
        self.assertEqual(sp.distance_km(sp), 0.0)
        self.assertIsNone(timezone.nearest(Coordinates(latitude=math.nan, longitude=0.0)))
        self.assertIsNone(timezone.nearest(Coordinates(latitude=91.0, longitude=0.0)))
        self.assertGreaterEqual(len(timezone.all()), 300)


if __name__ == "__main__":
    unittest.main()
