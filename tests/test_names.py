"""Unit tests for choros.names."""

import subprocess
import sys
import unittest
from pathlib import Path

from choros import names


class NamesTest(unittest.TestCase):
    def test_lazy_import(self) -> None:
        src = str(Path(__file__).resolve().parent.parent / "src")
        code = (
            f"import sys; sys.path.insert(0, {src!r}); import choros; "
            "assert 'choros.names' not in sys.modules; "
            "assert choros.names.country('BR', 'pt-BR') == 'Brasil'; "
            "assert 'choros.names' in sys.modules"
        )
        subprocess.run([sys.executable, "-c", code], check=True, capture_output=True, text=True)

    def test_locale_fallback_and_country_entries(self) -> None:
        self.assertEqual(names.country(" br ", " pt_BR-u-nu-latn "), "Brasil")
        self.assertEqual(names.country_short("US", "en"), "US")
        self.assertEqual(names.country("SA", "es-CO"), "Arabia Saudita")
        entry = names.country_entry("US", "en")
        self.assertEqual(entry.short if entry else None, "US")
        self.assertIsNone(names.country("ZZ", "en"))

    def test_other_names_and_timezone_aliases(self) -> None:
        self.assertEqual(names.region("019", "en"), "Americas")
        self.assertEqual(names.currency("usd", "en"), "US Dollar")
        self.assertEqual(names.currency_symbol("USD", "en"), "$")
        self.assertEqual(names.timezone_city("US/Eastern", "en"), "New York")
        self.assertEqual(names.timezone_city("Europe/Vienna", "en"), "Vienna")
        self.assertIsNone(names.timezone_city("Invalid/Zone", "en"))
        self.assertEqual(names.native_country("de"), "Deutschland")
        self.assertGreater(len(names.supported_locales()), 20)


if __name__ == "__main__":
    unittest.main()
