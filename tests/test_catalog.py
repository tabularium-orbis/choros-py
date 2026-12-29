import subprocess
import sys
import unittest
from dataclasses import FrozenInstanceError

from choros import DATA_VERSION, country, currency, subdivision


class CountryAndCurrencyTests(unittest.TestCase):
    def test_country_code_lookups_are_case_insensitive(self) -> None:
        self.assertEqual(country.by_alpha2("br").name, "Brazil")
        self.assertEqual(country.by_alpha3("bra").alpha2, "BR")
        self.assertEqual(country.by_numeric("076").alpha2, "BR")

    def test_code_lookups_ignore_surrounding_space(self) -> None:
        self.assertEqual(country.by_alpha2(" br\t").alpha2, "BR")
        self.assertEqual(country.by_alpha3(" BRA ").alpha2, "BR")
        self.assertEqual(country.by_numeric(" 076 ").alpha2, "BR")
        self.assertEqual(currency.by_code(" usd\t").code, "USD")
        self.assertEqual(currency.by_numeric(" 840 ").code, "USD")

    def test_currency_code_lookups_are_case_insensitive(self) -> None:
        self.assertEqual(currency.by_code("usd").name, "US Dollar")
        self.assertEqual(currency.by_numeric("840").code, "USD")
        self.assertEqual(currency.by_numeric("999").code, "XXX")

    def test_unknown_codes_return_none(self) -> None:
        self.assertIsNone(country.by_alpha2("ZZ"))
        self.assertIsNone(country.by_alpha3("ZZZ"))
        self.assertIsNone(country.by_numeric("999"))
        self.assertIsNone(currency.by_code("ZZZ"))
        self.assertIsNone(currency.by_numeric("000"))

    def test_country_name_lookups(self) -> None:
        for name, code in (
            (" bRaZiL ", "BR"),
            ("Federative Republic of Brazil", "BR"),
            ("Czech Republic", "CZ"),
            ("TURKIYE", "TR"),
            ("Co\u0302te d\u2019Ivoire", "CI"),
        ):
            self.assertEqual(country.by_name(name).alpha2, code)
        for name in ("", " ", "BR", "Atlantis"):
            self.assertIsNone(country.by_name(name))
        for record in country.all():
            for name in (record.name, record.official_name, *record.aliases):
                if name is not None:
                    self.assertEqual(country.by_name(name), record)

    def test_currency_name_lookups(self) -> None:
        self.assertEqual(currency.by_name(" brazilian REAL ").code, "BRL")
        self.assertEqual(currency.by_name("Bolivar Soberano").code, "VES")
        for name in ("", " ", "BRL", "Galactic Credit"):
            self.assertIsNone(currency.by_name(name))
        for record in currency.all():
            if record.code != "VED":
                self.assertEqual(currency.by_name(record.name), record)

    def test_kosovo_has_no_numeric_code(self) -> None:
        kosovo = country.by_alpha3("XKX")
        self.assertEqual((kosovo.name, kosovo.numeric), ("Kosovo", ""))
        self.assertIsNone(country.by_numeric(""))

    def test_country_details(self) -> None:
        brazil = country.by_alpha2("BR")
        self.assertEqual(brazil.capital, "Brasília")
        self.assertEqual(brazil.region_name, "Americas")
        self.assertEqual(brazil.subregion_name, "South America")
        self.assertEqual(brazil.currencies, ("BRL",))
        self.assertEqual(brazil.languages, ("pt",))
        self.assertEqual(brazil.calling_codes, ("55",))
        self.assertEqual(brazil.tld, ".br")
        self.assertTrue(brazil.independent)
        self.assertFalse(brazil.user_assigned)
        self.assertTrue(country.by_alpha2("XK").user_assigned)
        self.assertIsNone(country.by_alpha2("AQ").capital)

    def test_currency_details(self) -> None:
        real = currency.by_code("BRL")
        self.assertEqual((real.symbol, real.minor_units), ("R$", 2))
        self.assertEqual(real.countries, ("BR",))
        self.assertEqual(currency.by_code("JPY").minor_units, 0)
        self.assertIsNone(currency.by_code("XAU").symbol)

    def test_countries_and_currencies_refer_to_each_other(self) -> None:
        by_country = {(c.alpha2, code) for c in country.all() for code in c.currencies}
        by_currency = {(code, c.code) for c in currency.all() for code in c.countries}
        self.assertEqual(by_country, by_currency)

    def test_catalogs_are_sorted_and_versioned(self) -> None:
        self.assertEqual(len(country.all()), 250)
        self.assertEqual(len(currency.all()), 178)
        country_codes = [record.alpha2 for record in country.all()]
        currency_codes = [record.code for record in currency.all()]
        self.assertEqual(country_codes, sorted(country_codes))
        self.assertEqual(currency_codes, sorted(currency_codes))
        self.assertRegex(DATA_VERSION, r"^v1\.\d{8}\.\d+$")

    def test_non_ascii_letters_do_not_match_codes(self) -> None:
        # str.upper() turns these into SS, IN, SSD and SOS.
        self.assertIsNone(country.by_alpha2("\u00df"))
        self.assertIsNone(country.by_alpha2("\u0131n"))
        self.assertIsNone(country.by_alpha3("\u00dfd"))
        self.assertIsNone(currency.by_code("\u017fos"))
        self.assertIsNone(subdivision.by_code("\u0131n-ap"))
        self.assertEqual(subdivision.by_country("\u00df"), ())

    def test_catalogs_are_immutable_tuples_of_frozen_records(self) -> None:
        self.assertIsInstance(country.all(), tuple)
        self.assertIsInstance(currency.all(), tuple)
        brazil = country.by_alpha2("BR")
        self.assertIsNotNone(brazil)
        with self.assertRaises(FrozenInstanceError):
            brazil.name = "Not Brazil"


class SubdivisionTests(unittest.TestCase):
    def test_code_and_country_lookups(self) -> None:
        subdivision_record = subdivision.by_code(" br-sp ")
        self.assertIsNotNone(subdivision_record)
        self.assertEqual(subdivision_record.name, "São Paulo")
        self.assertEqual(subdivision.country_for_code("br-sp"), "BR")
        self.assertIsNone(subdivision.by_code("ZZ-XX"))
        self.assertIsNone(subdivision.country_for_code("ZZ-XX"))
        self.assertEqual(len(subdivision.by_country("br")), 27)

    def test_name_lookup_ignores_diacritics_and_finds_alternate_names(self) -> None:
        self.assertEqual(subdivision.by_name("BR", "Sao Paulo").code, "BR-SP")
        self.assertEqual(subdivision.by_name("ES", "Cataluna").code, "ES-CT")
        self.assertEqual(subdivision.by_name("TR", "KIRKLARELI").code, "TR-39")
        self.assertEqual(subdivision.by_name("VN", "nam dinh").code, "VN-67")
        self.assertIsNone(subdivision.by_name("BR", "not a state"))

    def test_countries_have_coordinates(self) -> None:
        brazil = country.by_alpha2("BR").coordinates
        self.assertAlmostEqual(brazil.latitude, -23.5333, delta=0.1)
        self.assertAlmostEqual(brazil.longitude, -46.6167, delta=0.1)
        australia = country.by_alpha2("AU").coordinates
        self.assertAlmostEqual(australia.latitude, -33.8667, delta=0.1)
        self.assertAlmostEqual(australia.longitude, 151.2167, delta=0.1)
        without = [record.alpha2 for record in country.all() if record.coordinates is None]
        self.assertEqual(without, ["BV", "HM"])

    def test_category_and_parent_queries(self) -> None:
        states = subdivision.by_category("BR", "state")
        self.assertEqual(len(states), 26)
        self.assertTrue(all(record.category == "State" for record in states))
        self.assertIn("BR-SP", {record.code for record in states})

        children = subdivision.children("az-nx")
        self.assertEqual(
            [record.code for record in children],
            [
                "AZ-BAB",
                "AZ-CUL",
                "AZ-KAN",
                "AZ-NV",
                "AZ-ORD",
                "AZ-SAD",
                "AZ-SAH",
                "AZ-SAR",
            ],
        )
        self.assertIn("AZ-NX", {record.code for record in subdivision.top_level("AZ")})

    def test_subdivisions_load_on_first_use(self) -> None:
        script = """
import sys, choros
assert not [name for name in sys.modules if "subdivision" in name]
assert not hasattr(choros, "missing")
assert choros.subdivision.by_code("BR-SP").name == "São Paulo"
"""
        subprocess.run([sys.executable, "-X", "utf8", "-c", script], check=True)

    def test_catalog_contains_pinned_snapshot(self) -> None:
        self.assertEqual(len(subdivision.all()), 5046)


if __name__ == "__main__":
    unittest.main()
