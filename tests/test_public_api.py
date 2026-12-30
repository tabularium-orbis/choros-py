"""Verify public module exports, docstrings, and typing marker consistency."""

import importlib
import inspect
import pathlib
import unittest

import choros

PUBLIC_MODULES = (
    "address",
    "country",
    "currency",
    "geo",
    "group",
    "historic",
    "holidays",
    "locale",
    "names",
    "phone",
    "preferences",
    "search",
    "subdivision",
    "timezone",
    "travel",
)


class PublicAPITest(unittest.TestCase):
    def test_every_public_module_exports_documented_symbols(self) -> None:
        self.assertTrue(hasattr(choros, "__all__"))
        for name in choros.__all__:
            self.assertTrue(hasattr(choros, name), f"choros missing {name!r}")

        for mod_name in PUBLIC_MODULES:
            self.assertIn(mod_name, choros.__all__)
            mod = importlib.import_module(f"choros.{mod_name}")
            self.assertTrue(mod.__doc__, f"choros.{mod_name} missing module docstring")
            exports = getattr(mod, "__all__", None)
            self.assertIsNotNone(exports, f"choros.{mod_name} missing __all__")
            assert exports is not None
            for sym_name in exports:
                sym = getattr(mod, sym_name)
                if inspect.isfunction(sym) or inspect.isclass(sym):
                    self.assertTrue(
                        inspect.getdoc(sym),
                        f"choros.{mod_name}.{sym_name} missing docstring",
                    )

    def test_py_typed_marker_is_shipped(self) -> None:
        pkg_dir = pathlib.Path(choros.__file__).resolve().parent
        self.assertTrue((pkg_dir / "py.typed").is_file())


if __name__ == "__main__":
    unittest.main()
