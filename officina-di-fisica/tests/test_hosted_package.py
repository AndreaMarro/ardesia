"""Check the hosted package boundaries and the fonts actually visible to Chromium."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest


class HostedPackage(unittest.TestCase):
    def test_root_editorial_and_runtime_editorial_have_distinct_upload_rules(self):
        root = Path(__file__).resolve().parents[1]
        paths = ["editorial/reviews/example.json", "tools/corpus_engineering/example.py",
                 "server/editorial/service.py", "tools/inventario.py"]
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory)
            subprocess.run(["git", "init", "--quiet"], cwd=fixture, check=True)
            (fixture / ".gitignore").write_bytes((root / ".vercelignore").read_bytes())
            ignored = subprocess.check_output(["git", "check-ignore", "--no-index", "--", *paths],
                                              cwd=fixture, text=True).splitlines()
        self.assertEqual(ignored, paths[:2])

    @unittest.skipUnless(shutil.which("fc-match"), "Fontconfig is needed to exercise the Linux font selection")
    def test_scientific_fallback_is_visible_in_the_hosted_renderer_environment(self):
        root = Path(__file__).resolve().parents[1]
        # Import the real hosted entry in a subprocess so its environment cannot
        # change database or font settings for any other test.
        probe = textwrap.dedent("""
            import os
            from pathlib import Path
            import subprocess
            from api import index
            from server.adapters import cloud_chrome

            binary = Path(os.environ["XDG_DATA_HOME"]).parent / "chromium"
            matches = subprocess.check_output(
                ["fc-match", "--format", "%{file}", "sans:charset=207b"],
                env=cloud_chrome.environment(binary), text=True,
            )
            print(matches)
        """)
        matched = subprocess.check_output([sys.executable, "-c", probe], cwd=root,
                                          env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), text=True)
        self.assertEqual(Path(matched.strip()).resolve(),
                         (root / "multidiscipline/print-fonts/DejaVuSans.ttf").resolve())
