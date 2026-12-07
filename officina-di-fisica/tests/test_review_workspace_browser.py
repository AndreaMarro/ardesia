"""Run the v3 review consumer in the existing browser-enabled CI gate."""

import os
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(
    os.environ.get("ASTRA_CHROME") and (ROOT / "node_modules/playwright/package.json").exists(),
    "Requires configured Chromium and pinned Playwright; standalone scripts remain runnable",
)
class ReviewWorkspaceBrowser(unittest.TestCase):
    def test_profiles_complete_inventory_and_server_resume(self):
        env = {**os.environ, "CRIC_REVIEW_WORKSPACE_EVIDENCE": str(ROOT / "var/arch/browser/review-workspace")}
        env.pop("CRIC_REVIEW_WORKSPACE_ORIGIN", None)
        subprocess.run(["node", "tests/browser-review-workspace.mjs"], cwd=ROOT, env=env, check=True, timeout=300)

    def test_native_review_dock_composition(self):
        env = {**os.environ, "REVIEW_PAGE_OUTPUT_DIR": str(ROOT / "var/arch/browser/review-page")}
        subprocess.run(["node", "tests/browser-review-page.mjs"], cwd=ROOT, env=env, check=True, timeout=240)

    def test_input_and_resource_ownership_during_async_save(self):
        env = {**os.environ, "CRIC_REVIEW_RACES_EVIDENCE": str(ROOT / "var/arch/browser/review-races")}
        subprocess.run(["node", "tests/browser-review-races.mjs"], cwd=ROOT, env=env, check=True, timeout=240)
