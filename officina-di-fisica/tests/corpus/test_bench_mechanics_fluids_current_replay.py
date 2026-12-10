"""Replay 035 on the current runtime without transferring historical credit."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.corpus_engineering import replay_benches_035 as m
from tools.corpus_engineering.pipeline import sha

CURRENT = (m.APP / "editorial/reviews/current/035"
           / "6c14b612b2af801ea070dbbc55eae314d0671676052583ece84a018074461abf")
DIGEST = "0c236937643b04e4aa1d5f690ab49f6ad74c78461133135aa73fdb69bccaea88"


class Current035Replay(unittest.TestCase):
    def test_explicit_report_and_unchanged_science(self):
        capture = json.loads((CURRENT / "capture.json").read_text())
        self.assertEqual(capture["reportSha256"], DIGEST)
        self.assertEqual(capture["runtime"], CURRENT.name)
        self.assertFalse(capture["publicationAuthorized"])
        result = m.replay_current(CURRENT / "report.json", CURRENT, DIGEST)
        self.assertEqual(result["browserRuntimeFingerprint"], CURRENT.name)
        self.assertEqual(result["actualBrowserCases"], 10)
        self.assertEqual(result["acceptedCount"], 5)
        self.assertEqual(result["runtimeCaseCount"], 378)
        self.assertEqual(result["humanApproval"], "NOT_RUN")
        self.assertEqual(result["newlyPublished"], 0)

    def test_historical_gate_and_digest_are_not_rebound(self):
        old = m.APP / "editorial/reviews/bench-mechanics-fluids-035-browser.json"
        self.assertEqual(sha(old.read_bytes()), m.HISTORICAL_BROWSER_SHA)
        with self.assertRaisesRegex(ValueError, "instrument/runtime stale"):
            m.historical.browser_evidence()
        with self.assertRaisesRegex(ValueError, "instrument/runtime stale"):
            m.browser_evidence(old, m.APP / "editorial/assets/reviews/bench-mechanics-fluids-035",
                               m.HISTORICAL_BROWSER_SHA)
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            m.browser_evidence(CURRENT / "report.json", CURRENT, "0" * 64)

    def test_partial_selection_fails_closed(self):
        import itertools
        for supplied in itertools.product((False, True), repeat=3):
            if all(supplied) or not any(supplied):
                continue
            args = [v if present else None for v, present in
                    zip((CURRENT / "report.json", CURRENT, DIGEST), supplied)]
            with self.subTest(supplied=supplied):
                with self.assertRaisesRegex(ValueError, "Provide file, images and expected_sha together"):
                    m.browser_evidence(*args)

    def test_adversarial_current_replays(self):
        report = json.loads((CURRENT / "report.json").read_text())
        mutations = [
            ("runtime", lambda r: r["runtimeFingerprint"].update(sha256="0" * 64), "instrument/runtime stale"),
            ("collector", lambda r: r.update(instrumentSha256="0" * 64), "instrument/runtime stale"),
            ("database", lambda r: r.update(database="production"), "safety requirements"),
            ("publication", lambda r: r.update(newPublications=1), "safety requirements"),
            ("approval", lambda r: r.update(humanApproval="APPROVED"), "safety requirements"),
            ("page", lambda r: r.update(pageErrors=["error"]), "Incomplete bench UI paths"),
            ("count", lambda r: r["records"].pop(), "Incomplete bench UI paths"),
            ("answer", lambda r: r["records"][0].update(independentlySolvedAssessments=[999]), "mathematics/integration incomplete"),
            ("image", lambda r: r["imageSha256ByName"].update({"LAB3D-01-2d.png": "0"*64}), "Inspected bench figure changed"),
            ("prediction", lambda r: r["records"][0].update(predictionChoice=99), "identity or prediction differs"),
            ("purpose", lambda r: r.update(purpose="publication"), "identity or prediction differs"),
        ]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "report.json"
            for name, mutate, reason in mutations:
                changed = deepcopy(report)
                mutate(changed)
                path.write_text(json.dumps(changed))
                with self.subTest(name=name):
                    with self.assertRaisesRegex(ValueError, reason):
                        m.replay_current(path, CURRENT, sha(path.read_bytes()))

    def test_independent_science_failure_cannot_inherit_browser_credit(self):
        with patch.object(m.historical, "verify", return_value=[]):
            with self.assertRaisesRegex(ValueError, "incomplete or duplicate IDs"):
                m.replay_current(CURRENT / "report.json", CURRENT, DIGEST)


if __name__ == "__main__":
    unittest.main()
