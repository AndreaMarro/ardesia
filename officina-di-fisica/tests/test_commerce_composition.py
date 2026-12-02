"""Commercial presentation hooks must reject a changed/ambiguous native client."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from multidiscipline import frontend


ROOT = Path(__file__).resolve().parents[1]
ACCOUNT = ROOT / "static/js/account.js"
ANCHORS = (
    '<p class="small">Ordine ${esc(o.id)} · ${date(o.stamp)}</p>',
    '''${contents ? '<p class="small">' + contents + '</p>' : ''}''',
    '<h3>Dall’ordine all’accesso</h3>',
    '<li>I materiali acquistati compaiono nel tuo studio.</li>',
    '    const show = () => {',
)


class CommerceComposition(unittest.TestCase):
    def tearDown(self):
        frontend.compose_asset.cache_clear()

    def test_commerce_hooks_leave_native_account_and_shared_state_unchanged(self):
        before = ACCOUNT.read_bytes()
        frontend.compose_asset.cache_clear()
        source = frontend.compose_asset("js/account.js").decode()
        self.assertEqual(ACCOUNT.read_bytes(), before)
        self.assertIn("from '/js/ui.js'", source)
        self.assertNotIn("from '/multidiscipline/js/ui.js'", source)
        self.assertEqual(source.count("from '/multidiscipline/js/commerce-promise.js'"), 1)
        self.assertIn("${euro(o.cents)}", source)
        self.assertIn("const s = o.snapshot;", source)
        self.assertNotIn("commerce-promise.js", before.decode())

    def test_every_commercial_anchor_fails_closed_when_missing_or_ambiguous(self):
        original = ACCOUNT.read_text()
        for anchor in ANCHORS:
            self.assertEqual(original.count(anchor), 1)
            variants = {"missing": original.replace(anchor, "changed native source", 1),
                        "ambiguous": original + "\n" + anchor}
            for kind, source in variants.items():
                with self.subTest(anchor=anchor, kind=kind), tempfile.TemporaryDirectory() as folder:
                    native = Path(folder)
                    (native / "js").mkdir()
                    (native / "js/account.js").write_text(source)
                    with patch.object(frontend, "_STATIC", native):
                        frontend.compose_asset.cache_clear()
                        with self.assertRaisesRegex(ValueError, "Frontend hook in js/account.js needs review"):
                            frontend.compose_asset("js/account.js")


if __name__ == "__main__":
    unittest.main()
