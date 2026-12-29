import unittest
from dataclasses import FrozenInstanceError

from choros import (
    DATA_VERSION,
    by_alpha2,
    by_alpha3,
    by_country_numeric,
    by_currency_code,
    by_currency_numeric,
    countries,
    currencies,
    subdivision,
)


class CountryAndCurrencyTests(unittest.TestCase):
    def test_country_code_lookups_are_case_insensitive(self) -> None:
        self.assertEqual(by_alpha2("br").name, "Brazil")
        self.assertEqual(by_alpha3("bra").alpha2, "BR")
        self.assertEqual(by_country_numeric("076").alpha2, "BR")

    def test_currency_code_lookups_are_case_insensitive(self) -> None:
        self.assertEqual(by_currency_code("usd").name, "US Dollar")
        self.assertEqual(by_currency_numeric("840").code, "USD")
        self.assertEqual(by_currency_numeric("999").code, "XXX")

    def test_unknown_codes_return_none(self) -> None:
        self.assertIsNone(by_alpha2("ZZ"))
        self.assertIsNone(by_alpha3("ZZZ"))
        self.assertIsNone(by_country_numeric("999"))
        self.assertIsNone(by_currency_code("ZZZ"))
        self.assertIsNone(by_currency_numeric("000"))

    def test_kosovo_has_no_numeric_code(self) -> None:
        kosovo = by_alpha3("XKX")
        self.assertEqual((kosovo.name, kosovo.numeric), ("Kosovo", ""))
        self.assertIsNone(by_country_numeric(""))

    def test_country_details(self) -> None:
        brazil = by_alpha2("BR")
        self.assertEqual(brazil.capital, "Brasília")
        self.assertEqual(brazil.region_name, "Americas")
        self.assertEqual(brazil.subregion_name, "South America")
        self.assertEqual(brazil.currencies, ("BRL",))
        self.assertEqual(brazil.languages, ("pt",))
        self.assertEqual(brazil.calling_codes, ("55",))
        self.assertEqual(brazil.tld, ".br")
        self.assertTrue(brazil.independent)
        self.assertFalse(brazil.user_assigned)
        self.assertTrue(by_alpha2("XK").user_assigned)
        self.assertIsNone(by_alpha2("AQ").capital)

    def test_currency_details(self) -> None:
        real = by_currency_code("BRL")
        self.assertEqual((real.symbol, real.minor_units), ("R$", 2))
        self.assertEqual(real.countries, ("BR",))
        self.assertEqual(by_currency_code("JPY").minor_units, 0)
        self.assertIsNone(by_currency_code("XAU").symbol)

    def test_countries_and_currencies_refer_to_each_other(self) -> None:
        by_country = {(c.alpha2, code) for c in countries() for code in c.currencies}
        by_currency = {(code, c.code) for c in currencies() for code in c.countries}
        self.assertEqual(by_country, by_currency)

    def test_catalogs_are_sorted_and_versioned(self) -> None:
        self.assertEqual(len(countries()), 250)
        self.assertEqual(len(currencies()), 178)
        country_codes = [country.alpha2 for country in countries()]
        currency_codes = [currency.code for currency in currencies()]
        self.assertEqual(country_codes, sorted(country_codes))
        self.assertEqual(currency_codes, sorted(currency_codes))
        self.assertRegex(DATA_VERSION, r"^v1\.\d{8}\.\d+$")

    def test_non_ascii_letters_do_not_match_codes(self) -> None:
        # str.upper() turns these into SS, IN, SSD and SOS.
        self.assertIsNone(by_alpha2("\u00df"))
        self.assertIsNone(by_alpha2("\u0131n"))
        self.assertIsNone(by_alpha3("\u00dfd"))
        self.assertIsNone(by_currency_code("\u017fos"))
        self.assertIsNone(subdivision.by_code("\u0131n-ap"))
        self.assertEqual(subdivision.by_country("\u00df"), ())

    def test_catalogs_are_immutable_tuples_of_frozen_records(self) -> None:
        self.assertIsInstance(countries(), tuple)
        self.assertIsInstance(currencies(), tuple)
        brazil = by_alpha2("BR")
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

    def test_catalog_contains_pinned_snapshot(self) -> None:
        self.assertEqual(len(subdivision.all_subdivisions()), 5046)


if __name__ == "__main__":
    unittest.main()
