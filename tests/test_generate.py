import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import generate

# SHA-256 of "[]".
EMPTY = "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945"


class GenerateTest(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.data = Path(temp.name)
        patcher = mock.patch.object(generate, "DATA", self.data)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_files_must_match_the_manifest(self) -> None:
        manifest = {"files": {"countries.json": {"sha256": EMPTY}}}
        path = self.data / "countries.json"
        path.write_text("[]", encoding="utf-8")
        self.assertEqual(generate.load_records("countries.json", manifest), [])
        path.write_text("[1]", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "does not match"):
            generate.load_records("countries.json", manifest)

    def test_unknown_schema_is_rejected(self) -> None:
        path = self.data / "manifest.json"
        path.write_text(json.dumps({"schema_version": 2}), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "schema_version 2"):
            generate.load_manifest()

    def test_flag(self) -> None:
        self.assertEqual(generate.flag("BR"), "🇧🇷")

    def test_coordinates_are_checked(self) -> None:
        self.assertEqual(
            generate.coordinates({"latitude": 42, "longitude": -20.5}),
            "Coordinates(latitude=42.0, longitude=-20.5)",
        )
        self.assertEqual(generate.coordinates(None), "None")
        self.assertEqual(generate.coordinates({"latitude": 0, "longitude": 0}), "None")
        with self.assertRaises(ValueError):
            generate.coordinates({"latitude": 91, "longitude": 0})


if __name__ == "__main__":
    unittest.main()
