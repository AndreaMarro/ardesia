"""The upload must omit editorial drafts and include the runtime author workspace."""
from pathlib import Path
import subprocess
import tempfile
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
