"""Exercise the local review consumer in the existing browser-enabled CI gate."""
import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(
    os.environ.get("ASTRA_CHROME") and (ROOT / "node_modules/playwright/package.json").exists(),
    "Requires the configured Chromium and pinned Playwright; standalone scripts remain runnable",
)
class DaianaReviewBrowser(unittest.TestCase):
    def test_native_annotations(self):
        env = {**os.environ, "ANN_OUTPUT_DIR": str(ROOT / "var/arch/browser/daiana-annotations")}
        env.pop("ANN_REVIEW_URL", None)
        subprocess.run(["node", "tests/browser-daiana-annotations.mjs"], cwd=ROOT, env=env, check=True, timeout=240)

    def test_questionnaire_backup_and_return(self):
        env = {**os.environ, "CRIC_REVIEW_EVIDENCE": str(ROOT / "var/arch/browser/daiana-session")}
        env.pop("CRIC_REVIEW_ORIGIN", None)
        subprocess.run(["node", "tests/browser-daiana-session.mjs"], cwd=ROOT, env=env, check=True, timeout=240)
