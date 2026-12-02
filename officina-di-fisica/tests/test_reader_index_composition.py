"""Reject absent/ambiguous native lifecycle hooks instead of silently leaking them."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from multidiscipline import frontend


ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "static/js/app.js"
ANCHORS = (
    "  const reading = main.querySelector('.lettura-contenuto');",
    "      main.replaceChildren(prior.fragment);",
)


class ReaderIndexComposition(unittest.TestCase):
    def tearDown(self):
        frontend.compose_asset.cache_clear()

    def test_composed_reader_preserves_native_source_and_shared_state(self):
        before = APP.read_bytes()
        frontend.compose_asset.cache_clear()
        source = frontend.compose_asset("js/app.js").decode()
        self.assertEqual(APP.read_bytes(), before)
        self.assertIn("from '/js/ui.js'", source)
        self.assertNotIn("from '/multidiscipline/js/ui.js'", source)
        self.assertTrue(frontend.public_asset("js/lettore-indice.js"))

    def test_initial_and_restored_reader_hooks_fail_closed(self):
        original = APP.read_text()
        for anchor in ANCHORS:
            self.assertEqual(original.count(anchor), 1)
            variants = {"missing": original.replace(anchor, "changed native source", 1),
                        "ambiguous": original + "\n" + anchor}
            for kind, source in variants.items():
                with self.subTest(anchor=anchor, kind=kind), tempfile.TemporaryDirectory() as folder:
                    native = Path(folder)
                    (native / "js").mkdir()
                    (native / "js/app.js").write_text(source)
                    with patch.object(frontend, "_STATIC", native):
                        frontend.compose_asset.cache_clear()
                        with self.assertRaisesRegex(ValueError, "Frontend hook in js/app.js needs review"):
                            frontend.compose_asset("js/app.js")


if __name__ == "__main__":
    unittest.main()
