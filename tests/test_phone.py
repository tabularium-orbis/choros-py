"""Unit tests for the choros.phone module."""

import subprocess
import sys
import unittest

from choros import phone


class PhoneTest(unittest.TestCase):
    def test_lazy_import_stays_unloaded_on_top_level_import(self) -> None:
        script = "import sys, choros; assert 'choros.phone' not in sys.modules"
        subprocess.run([sys.executable, "-c", script], check=True)

    def test_all_example_numbers_validate_and_round_trip(self) -> None:
        self.assertGreaterEqual(len(phone.all()), 230)
        for meta in phone.all():
            if not meta.example_number:
                continue
            self.assertTrue(
                phone.validate_national(meta.country, meta.example_number),
                f"{meta.country}: example {meta.example_number!r} failed validate_national",
            )
            e164 = f"+{meta.calling_code}{meta.example_number}"
            self.assertTrue(
                phone.validate_e164(e164),
                f"{meta.country}: example {e164!r} failed validate_e164",
            )
            cands = phone.parse_e164_candidates(e164)
            self.assertTrue(
                any(c.country == meta.country for c in cands),
                f"{meta.country}: missing from candidates for {e164!r}",
            )

    def test_phone_number_methods(self) -> None:
        num = phone.parse_e164("+55 11 96123-4567")
        self.assertEqual(str(num), "+5511961234567")
        self.assertEqual(num.country, "BR")
        self.assertEqual(num.type, "mobile")
        self.assertEqual(num.format_national(), "(11) 96123-4567")
        self.assertEqual(num.format_international(), "+55 11 96123-4567")
        self.assertEqual(num.rfc3966("123"), "tel:+5511961234567;ext=123")


if __name__ == "__main__":
    unittest.main()
