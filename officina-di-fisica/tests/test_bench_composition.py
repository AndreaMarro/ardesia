"""Both the Python host and the static pack mount the same experiment module."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from multidiscipline import frontend
from multidiscipline.web import PHYSICS_HOST_ROUTES


class BenchDifferenceUnits(unittest.TestCase):
    def test_only_the_default_difference_label_changes(self):
        name = "js/banchi/voci/esperimento.js"
        native = (frontend._STATIC / name).read_text(encoding="utf-8")
        label = "m.unit === '%' ? 'punti percentuali' : (m.unit === '1' ? '' : m.unit)"
        served = frontend.physics_host_asset(name).decode()
        self.assertEqual(PHYSICS_HOST_ROUTES["/" + name], name)
        self.assertEqual(served.count(label), 1)
        self.assertEqual(served.replace(label, "m.unit === '1' ? '' : m.unit"), native)
        self.assertIn("from './engines.js'", served)

    def test_native_anchor_change_requires_review(self):
        name = "js/banchi/voci/esperimento.js"
        original = (frontend._STATIC / name).read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            mirror = root / name
            mirror.parent.mkdir(parents=True)
            for variant in (original.replace("stabile(s.y - y0)", "s.y - y0"), original + original):
                mirror.write_text(variant, encoding="utf-8")
                with patch.object(frontend, "_STATIC", root):
                    frontend.physics_host_asset.cache_clear()
                    with self.assertRaisesRegex(ValueError, "needs review"):
                        frontend.physics_host_asset(name)
        frontend.physics_host_asset.cache_clear()
