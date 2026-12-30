"""Unit tests for the choros.address module and choros.search.subdivisions."""

import subprocess
import sys
import unittest

from choros import AddressInput, address, search


class AddressTest(unittest.TestCase):
    def test_lazy_imports_stay_unloaded_on_top_level_import(self) -> None:
        script = (
            "import sys, choros; "
            "assert 'choros.address' not in sys.modules; "
            "assert 'choros._generated_search_subdivisions' not in sys.modules"
        )
        subprocess.run([sys.executable, "-c", script], check=True)

    def test_all_postal_examples_validate(self) -> None:
        self.assertGreaterEqual(len(address.all()), 240)
        for fmt in address.all():
            if fmt.postal_code_pattern and fmt.postal_code_example:
                self.assertTrue(
                    address.validate_postal_code(fmt.country, fmt.postal_code_example),
                    f"{fmt.country}: example {fmt.postal_code_example!r} failed "
                    f"pattern {fmt.postal_code_pattern!r}",
                )

    def test_render_validate_and_subdivision_search(self) -> None:
        us = address.render(
            "US",
            AddressInput(
                name="Jane Doe",
                street_lines=("1600 Amphitheatre Pkwy",),
                city="Mountain View",
                state="CA",
                postal_code="94043",
            ),
        )
        self.assertEqual(us, ("Jane Doe", "1600 Amphitheatre Pkwy", "MOUNTAIN VIEW, CA 94043"))

        jp_latin = address.render_latin(
            "JP",
            AddressInput(
                name="Taro Yamada",
                street_lines=("1-1 Wakabayashi",),
                state="Tokyo",
                postal_code="154-0023",
            ),
        )
        self.assertEqual(jp_latin, ("Taro Yamada", "1-1 Wakabayashi, TOKYO", "154-0023"))

        self.assertTrue(address.validate_postal_code("GB", " sw1a 1aa "))
        self.assertFalse(address.validate_postal_code("GB", "ſw1a 1aa"))
        self.assertTrue(address.validate_subdivision_postal_code("BR", "São Paulo", "13000-000"))
        self.assertFalse(address.validate_subdivision_postal_code("US", "CA", "10001"))

        self.assertEqual([s.code for s in search.subdivisions("Tokyo")], ["JP-13"])
        self.assertEqual([s.code for s in search.subdivisions("CA", ("US",))], ["US-CA"])


if __name__ == "__main__":
    unittest.main()
