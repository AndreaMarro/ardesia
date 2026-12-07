"""Check the hosted package boundaries and the fonts actually visible to Chromium."""
import glob
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
import zipfile


class HostedPackage(unittest.TestCase):
    def function_exclusions(self, directory):
        root = Path(__file__).resolve().parents[1]
        config = json.loads((root / "vercel.json").read_text())
        pattern = config["functions"]["api/index.py"].get("excludeFiles", "")
        # The configuration uses one brace group of ordinary root-relative
        # globs, the documented Python bundler contract. Do not treat
        # includeFiles as an allowlist: Python includes the project by default.
        patterns = pattern[1:-1].split(",") if pattern.startswith("{") and pattern.endswith("}") else [pattern]
        excluded = set()
        for item in patterns:
            if item:
                self.assertNotIn("{", item, "Keep the bundle rules as simple root-relative globs")
                excluded.update(glob.glob(item, root_dir=directory, recursive=True, include_hidden=True))
        return excluded

    def test_function_zip_excludes_archives_but_preserves_authorized_runtime(self):
        runtime = {
            "api/index.py", "server/store.py", "server/editorial/service.py",
            "multidiscipline/frontend.py", "multidiscipline/print-fonts/DejaVuSans.ttf",
            "content/catalog.json", "contracts/openapi.json", "policies/exams.json",
            "migrations/001_initial.sql", "static/figures/C1-aree.svg",
            "materials/C6-dispensa.pdf", "extensions/example/1/engine.js",
            "tools/inventario.py", "review-build.json",
            ".venv/lib/python3.12/site-packages/libsql/native.so",
        }
        development = {
            "editorial/reviews/upstream-artifact.zip.part-001", "docs/evidence/report.json",
            "tests/test_hosted_package.py", "preview/corpus/courses/C1.json",
            "public/corpus-revisione/courses/C1.json", "distribuzione/Officina.zip",
            "examples/sample.json", "tools/corpus_engineering/review.py",
            "node_modules/package/index.js", "var/officina.sqlite3", "data/private.json",
            ".git/objects/example", ".env.local", "server/__pycache__/store.pyc",
        }
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory)
            for name in runtime | development:
                target = fixture / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(name.encode())
            excluded = self.function_exclusions(fixture)
            archive = fixture / "function.zip"
            with zipfile.ZipFile(archive, "w") as package:
                for name in sorted((runtime | development) - excluded):
                    package.write(fixture / name, name)
            with zipfile.ZipFile(archive) as package:
                self.assertEqual(set(package.namelist()), runtime)
                self.assertEqual(sum(item.file_size for item in package.infolist()),
                                 sum(len(name.encode()) for name in runtime))
            # excludeFiles changes the function ZIP, not the source available
            # to the static build or the independently served review material.
            self.assertTrue((fixture / "preview/corpus/courses/C1.json").is_file())
            self.assertTrue((fixture / "public/corpus-revisione/courses/C1.json").is_file())

    def test_tracked_function_sources_leave_room_for_python_dependencies(self):
        root = Path(__file__).resolve().parents[1]
        repository = root.parent
        if not (repository / ".git").exists():
            self.skipTest("The source budget uses the repository's tracked Git inventory")
        entries = subprocess.check_output(
            ["git", "ls-tree", "-r", "-l", "-z", "HEAD:" + root.name], cwd=repository,
        )
        sizes = {}
        for entry in entries.split(b"\0"):
            if not entry:
                continue
            metadata, name = entry.split(b"\t", 1)
            mode, kind, oid, size = metadata.split()
            if kind == b"blob":
                sizes[name.decode()] = int(size)
        # A partial checkout can omit large tracked archives. Match the complete
        # Git inventory, using empty files so the probe never reads their bytes.
        with tempfile.TemporaryDirectory() as directory:
            inventory = Path(directory)
            for name in sizes:
                target = inventory / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.touch()
            excluded = self.function_exclusions(inventory)
        retained = {name: size for name, size in sizes.items() if name not in excluded}
        # A Git deployment made the 859 MB editorial archive reachable by the
        # Python builder. Budget uncompressed sources; dependencies and Python
        # bytecode are additional and still require an actual hosted build.
        self.assertLess(sum(retained.values()), 100_000_000,
                        "Function sources must leave at least 400 MB of the 500 MB limit for dependencies")
        runtime_roots = ("api/", "server/", "multidiscipline/", "content/", "contracts/",
                         "policies/", "migrations/", "static/", "materials/", "extensions/")
        required = {name for name in sizes if name.startswith(runtime_roots)
                    and not name.endswith(".pyc") and "/__pycache__/" not in name}
        self.assertTrue(required)
        self.assertFalse(required - retained.keys(), sorted(required - retained.keys()))
        self.assertIn("server/editorial/service.py", retained)
        self.assertIn("tools/inventario.py", retained)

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
