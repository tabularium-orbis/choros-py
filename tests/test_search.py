"""Unit tests for ranked search across countries, currencies, and timezones."""

import subprocess
import sys
import unittest

from choros import search


class SearchTests(unittest.TestCase):
    def test_countries_precedence_and_ranking(self) -> None:
        self.assertEqual([c.alpha2 for c in search.countries("BRN")], ["BN", "BH"])
        self.assertEqual(search.countries("🇯🇵")[0].alpha2, "JP")
        self.assertEqual(search.countries(".uk")[0].alpha2, "GB")
        self.assertEqual(search.countries("Brazli")[0].alpha2, "BR")
        self.assertEqual(search.countries("+999"), ())
        self.assertEqual(search.countries(""), ())
        plus1 = [c.alpha2 for c in search.countries("+1")]
        self.assertEqual(len(plus1), 25)
        self.assertEqual(plus1, sorted(plus1))

    def test_currencies_symbols_and_ties(self) -> None:
        self.assertEqual(search.currencies("r$")[0].code, "BRL")
        self.assertEqual(search.currencies("$")[0].code, "USD")
        self.assertEqual(search.currencies("euor")[0].code, "EUR")
        self.assertEqual([c.code for c in search.currencies("Bolivar Soberano")], ["VES", "VED"])
        self.assertEqual(search.currencies(""), ())

    def test_timezones_primary_and_secondary(self) -> None:
        self.assertEqual(search.timezones("Asia/Calcutta")[0].id, "Asia/Kolkata")
        self.assertEqual(search.timezones("tokoy")[0].id, "Asia/Tokyo")
        self.assertEqual(search.timezones("サンパウロ")[0].id, "America/Sao_Paulo")
        self.assertIn("America/Sao_Paulo", [z.id for z in search.timezones("Brasil")])
        self.assertEqual(search.timezones(""), ())

    def test_lazy_import_preserved(self) -> None:
        code = (
            "import sys, choros; "
            "assert 'choros.search' not in sys.modules; "
            "assert 'choros._generated_search' not in sys.modules; "
            "assert choros.search.countries('Brazli')[0].alpha2 == 'BR'; "
            "assert 'choros.timezone' not in sys.modules"
        )
        subprocess.run([sys.executable, "-c", code], check=True)


if __name__ == "__main__":
    unittest.main()
