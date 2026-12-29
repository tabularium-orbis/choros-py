"""Unit tests for choros.group, choros.locale, extended names, and extended search."""

import subprocess
import sys
import unittest

from choros import group, locale, names, search


class GroupAndLocaleTests(unittest.TestCase):
    def test_group_lookups(self) -> None:
        eu = group.by_code("eu")
        self.assertIsNotNone(eu)
        assert eu is not None
        self.assertEqual(eu.code, "EU")
        self.assertTrue(group.is_member("de", "eu"))
        self.assertFalse(group.is_member("br", "eu"))
        self.assertIn("MERCOSUR", [g.code for g in group.by_country("BR")])
        self.assertIn("NATO", [g.code for g in group.by_category("military")])
        self.assertEqual(len(group.member_countries("MERCOSUR")), len(group.members("MERCOSUR")))

    def test_locale_lookups_and_bcp47(self) -> None:
        pt = locale.by_language("por")
        self.assertIsNotNone(pt)
        assert pt is not None
        self.assertEqual(pt.code, "pt")
        arab = locale.likely_script("ar")
        self.assertIsNotNone(arab)
        assert arab is not None
        self.assertEqual(arab.code, "Arab")
        self.assertTrue(arab.is_rtl)

        tag = locale.parse_bcp47("PT_br")
        self.assertEqual(str(tag), "pt-BR")
        self.assertTrue(tag.is_valid())
        self.assertEqual(str(tag.maximize()), "pt-Latn-BR")
        self.assertEqual(str(tag.minimize()), "pt")
        self.assertFalse(tag.is_rtl)
        self.assertTrue(locale.parse_bcp47("ar").is_rtl)
        self.assertFalse(locale.parse_bcp47("ar-Latn").is_rtl)

        with self.assertRaises(locale.InvalidTagError):
            locale.parse_bcp47("zz-BR")

        matched = locale.match_accept_language(
            "en;q=0,fr;q=0.5,*;q=0.1",
            [locale.parse_bcp47("en-US"), locale.parse_bcp47("de"), locale.parse_bcp47("fr")],
        )
        self.assertEqual(str(matched), "fr")

    def test_names_and_search_extensions(self) -> None:
        self.assertEqual(names.group("EU", "pt-BR"), "União Europeia")
        self.assertEqual(names.language("por", "en"), "Portuguese")
        self.assertEqual(names.script("cyrl", "pt-BR"), "cirílico")
        self.assertEqual(names.native_language("ja"), "日本語")
        self.assertEqual(search.languages("Portuguse")[0].code, "pt")
        self.assertEqual(search.scripts("cirilico")[0].code, "Cyrl")
        self.assertEqual(search.groups("Schengn")[0].code, "SCHENGEN")

    def test_lazy_imports_preserved(self) -> None:
        code = (
            "import sys, choros; "
            "assert 'choros.group' not in sys.modules; "
            "assert 'choros.locale' not in sys.modules; "
            "assert choros.search.countries('Brazli')[0].alpha2 == 'BR'; "
            "assert 'choros._generated_search_locales' not in sys.modules; "
            "assert 'choros.locale' not in sys.modules"
        )
        subprocess.run([sys.executable, "-c", code], check=True)


if __name__ == "__main__":
    unittest.main()
