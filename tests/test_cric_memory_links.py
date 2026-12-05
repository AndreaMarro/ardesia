"""Bounded link-audit behavior; synthetic repositories and local HTTP only."""

from __future__ import annotations

from contextlib import redirect_stdout
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "bin/cric_memory_links.py"
SPEC = importlib.util.spec_from_file_location("cric_memory_links_test_module", SCRIPT)
links = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = links
SPEC.loader.exec_module(links)


class Workspace(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def put(self, path, text):
        destination = self.root / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text, encoding="utf-8")
        return destination

    def record(self, sources):
        self.put("docs/cric-memory/records/session.json", json.dumps({
            "nodes": [{"id": "TEST", "sources": sources}], "edges": []
        }))


class MarkdownAndLocalTests(Workspace):
    def test_links_include_references_images_html_and_balanced_destinations(self):
        content = """# Start
[guide](guide_(draft).md#parte) and ![figure](image.png)
[again][read]
[shortcut]
<a href="other.html#spot">read</a>
<https://example.test/a?x=1&amp;y=2>
`[code](not-a-link.md)`
```markdown
[fence](not-a-link-either.md)
```
[read]: guide.md#one
[shortcut]: <guide.md#two>
"""
        targets = {target for target, _ in links.markdown_links(content)}
        self.assertEqual(targets, {
            "guide_(draft).md#parte", "image.png", "guide.md#one", "guide.md#two",
            "other.html#spot", "https://example.test/a?x=1&y=2",
        })

    def test_unicode_duplicate_setext_and_explicit_fragments(self):
        content = """# Caffè e unità
# Caffè e unità
Dettaglio
---------
<a id="manuale"></a>
```text
# Solo codice
<a id="fake"></a>
```
"""
        self.put("docs/lesson.md", content)
        checker = links.Checker(self.root)
        for fragment in ("caff%C3%A8-e-unit%C3%A0", "caffè-e-unità-1", "dettaglio", "manuale", "L1-L4"):
            with self.subTest(fragment=fragment):
                result = checker.check(links.Link("docs/lesson.md#" + fragment, "test", local_source=True))
                self.assertEqual(result["status"], "LOCAL_VERIFIED")
        for fragment in ("solo-codice", "fake", "L999", "L3-L1"):
            self.assertEqual(checker.check(links.Link("docs/lesson.md#" + fragment, "test"))["status"], "ANCHOR_MISSING")

    def test_relative_markdown_links_and_root_relative_record_sources(self):
        self.put("docs/reference.md", "# Target\n")
        checker = links.Checker(self.root)
        self.assertEqual(checker.check(links.Link("../reference.md#target", "test", base="docs/cric-memory/README.md"))["status"], "LOCAL_VERIFIED")
        self.assertEqual(checker.check(links.Link("../reference.md", "test", local_source=True))["status"], "INVALID_LINK")
        self.assertEqual(checker.check(links.Link("../../../escape.md", "test", base="docs/cric-memory/README.md"))["status"], "INVALID_LINK")
        self.assertEqual(checker.check(links.Link("https://user:secret@example.test/a", "test"))["status"], "INVALID_LINK")
        self.assertEqual(checker.check(links.Link("//user:secret@example.test/a", "test"))["status"], "INVALID_LINK")

    def test_symlink_cannot_escape_repository(self):
        outside = self.root.parent / (self.root.name + "-outside")
        outside.write_text("# Outside\n")
        self.addCleanup(outside.unlink)
        (self.root / "escape.md").symlink_to(outside)
        self.assertEqual(links.Checker(self.root).check(links.Link("escape.md", "test"))["status"], "INVALID_LINK")

    def test_deduplicates_sources_and_markdown_without_claiming_remote_checks(self):
        self.put("docs/reference.md", "# Target\n")
        self.record([{"path": "docs/reference.md#target"}, {"url": "https://example.test/document"}])
        self.put("docs/cric-memory/README.md", "[go](../reference.md#target)\n")
        receipt = links.audit(self.root)
        self.assertEqual(receipt["summary"]["references"], 3)
        self.assertEqual(receipt["summary"]["unique_destinations"], 2)
        self.assertEqual(receipt["summary"]["statuses"], {"LOCAL_VERIFIED": 1, "REMOTE_NOT_CHECKED": 1})
        self.assertEqual(receipt["summary"]["http_requests"], 0)
        local = next(item for item in receipt["links"] if item["status"] == "LOCAL_VERIFIED")
        self.assertEqual(local["reference_count"], 2)
        self.assertEqual(len(local["origins"]), 2)

    def test_url_revision_annotations_do_not_multiply_http_destinations(self):
        self.record([{"url": "https://example.test/a", "revision": "old"},
                     {"url": "https://example.test/a", "revision": "new"}])
        receipt = links.audit(self.root, scan_markdown=False)
        self.assertEqual(receipt["summary"]["references"], 2)
        self.assertEqual(receipt["summary"]["unique_destinations"], 1)
        self.assertEqual(receipt["links"][0]["source_revisions"], ["new", "old"])

    def test_concurrent_document_change_invalidates_the_audit_snapshot(self):
        document = self.put("docs/cric-memory/README.md", "# Old\n[self](#old)\n")
        self.record([{"url": "https://example.test/a"}])

        class ChangingRemote(links.HTTPChecks):
            def check(self, url):
                document.write_text("# New\n[self](#new)\n")
                return {"status": "HTTP_VERIFIED", "detail": "synthetic response"}

        receipt = links.audit(self.root, remote=ChangingRemote())
        self.assertFalse(receipt["scope"]["stable_inputs"])
        self.assertEqual(receipt["input_changes"][0]["path"], "docs/cric-memory/README.md")
        self.assertGreater(receipt["summary"]["known_errors"], 0)

    def test_empty_scope_and_malformed_sources_fail_explicitly(self):
        self.assertGreater(links.audit(self.root, scan_markdown=False)["summary"]["known_errors"], 0)
        self.record([{"path": "x.md", "url": "https://example.test"}])
        receipt = links.audit(self.root, scan_markdown=False)
        self.assertEqual(len(receipt["input_errors"]), 1)

    def test_receipt_records_missing_files_and_does_not_infer_pdf_fragments(self):
        self.put("docs/a.pdf", "synthetic PDF placeholder")
        self.record([{"path": "docs/missing.md"}, {"path": "docs/a.pdf#page=2"}])
        receipt = links.audit(self.root, scan_markdown=False)
        self.assertEqual(receipt["summary"]["statuses"], {"FRAGMENT_UNVERIFIED": 1, "LOCAL_MISSING": 1})
        self.assertEqual(receipt["summary"]["known_errors"], 1)


class GitDestinationTests(Workspace):
    def setUp(self):
        super().setUp()
        self.git("init", "-q")
        self.git("config", "user.name", "Synthetic test")
        self.git("config", "user.email", "test@example.invalid")
        self.put("docs/lesson.md", "# Historical\n\nOriginal text.\n")
        self.put("docs/kept/keep.md", "# Kept\n")
        self.git("add", ".")
        self.git("commit", "-qm", "Synthetic reference")
        self.sha = self.git("rev-parse", "HEAD").strip()
        self.git("tag", "docs")
        self.git("branch", "docs/topic")

    def git(self, *args):
        result = subprocess.run(["git", *args], cwd=self.root, capture_output=True, check=True, text=True)
        return result.stdout

    def test_slash_branch_uses_longest_existing_revision(self):
        url = "https://github.com/AndreaMarro/ardesia/blob/docs/topic/docs/lesson.md#historical"
        result = links.Checker(self.root).check(links.Link(url, "test"))
        self.assertEqual(result["status"], "GIT_VERIFIED")
        self.assertEqual(result["revision"], "docs/topic")
        self.assertEqual(result["path"], "docs/lesson.md")
        self.assertEqual(result["commit"], self.sha)

    def test_immutable_url_uses_git_object_not_modified_working_file(self):
        self.put("docs/lesson.md", "# Current\n")
        checker = links.Checker(self.root)
        url = f"https://github.com/AndreaMarro/ardesia/blob/{self.sha}/docs/lesson.md#historical"
        self.assertEqual(checker.check(links.Link(url, "test"))["status"], "GIT_VERIFIED")
        self.assertEqual(checker.check(links.Link("docs/lesson.md#historical", "test"))["status"], "ANCHOR_MISSING")

    def test_known_missing_path_is_distinct_from_unknown_commit(self):
        checker = links.Checker(self.root)
        missing = f"https://github.com/AndreaMarro/ardesia/blob/{self.sha}/docs/absent.md"
        unknown = "https://github.com/AndreaMarro/ardesia/blob/" + "0" * 40 + "/docs/lesson.md"
        self.assertEqual(checker.check(links.Link(missing, "test"))["status"], "GIT_PATH_MISSING")
        self.assertEqual(checker.check(links.Link(unknown, "test"))["status"], "REMOTE_NOT_CHECKED")
        self.assertEqual(checker.check(links.Link(f"https://github.com/AndreaMarro/ardesia/blob/{self.sha}", "test"))["status"], "INVALID_LINK")
        self.assertEqual(checker.check(links.Link(f"https://github.com/AndreaMarro/ardesia/tree/{self.sha}/docs/", "test"))["status"], "GIT_VERIFIED")

    def test_only_sparse_omissions_can_use_head_for_missing_local_source(self):
        (self.root / "docs/lesson.md").unlink()
        self.assertEqual(links.Checker(self.root).check(links.Link("docs/lesson.md#historical", "test"))["status"], "LOCAL_MISSING")
        self.git("update-index", "--skip-worktree", "docs/lesson.md")
        result = links.Checker(self.root).check(links.Link("docs/lesson.md#historical", "test"))
        self.assertEqual(result["status"], "GIT_VERIFIED")
        self.assertTrue(result["sparse_checkout"])

    def test_explicit_local_revision_and_source_line_ranges(self):
        checker = links.Checker(self.root)
        result = checker.check(links.Link("docs/lesson.md#L1-L3", "test", revision=self.sha, local_source=True))
        self.assertEqual(result["status"], "GIT_VERIFIED")
        self.assertEqual(checker.check(links.Link("docs/lesson.md#L99", "test", revision=self.sha))["status"], "ANCHOR_MISSING")


class Handler(BaseHTTPRequestHandler):
    hits = []

    def do_GET(self):
        type(self).hits.append(self.path)
        if self.path == "/missing":
            self.send_error(404)
            return
        if self.path == "/forbidden":
            self.send_error(403)
            return
        if self.path == "/limited":
            self.send_error(429)
            return
        if self.path == "/doc.md":
            body, content_type = "# Caffè\n# Second\n".encode(), "text/plain; charset=utf-8"
        else:
            body, content_type = b'<h1 id="one">One</h1><h2 id="user-content-two">Two</h2>', "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


class HTTPDestinationTests(Workspace):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)

    def test_fragments_share_one_request_and_cache_preserves_observation(self):
        cache = self.root / "cache.json"
        remote = links.HTTPChecks(cache_path=cache)
        first = remote.check(self.base + "/doc#one")
        second = remote.check(self.base + "/doc#two")
        self.assertEqual(first["status"], "HTTP_VERIFIED")
        self.assertEqual(second["status"], "HTTP_VERIFIED")
        self.assertEqual(remote.requests, 1)
        self.assertEqual(remote.cache_hits, 1)
        remote.save()
        new = links.HTTPChecks(cache_path=cache, max_requests=0)
        reused = new.check(self.base + "/doc#one")
        self.assertTrue(reused["cached"])
        self.assertEqual(reused["observed_at"], first["observed_at"])
        self.assertEqual(new.requests, 0)

    def test_http_statuses_missing_anchor_and_plain_markdown(self):
        remote = links.HTTPChecks(max_requests=10)
        self.assertEqual(remote.check(self.base + "/missing")["status"], "HTTP_NOT_FOUND")
        self.assertEqual(remote.check(self.base + "/forbidden")["status"], "HTTP_UNAVAILABLE")
        self.assertEqual(remote.check(self.base + "/limited")["status"], "HTTP_UNAVAILABLE")
        self.assertEqual(remote.check(self.base + "/doc#absent")["status"], "FRAGMENT_UNVERIFIED")
        self.assertEqual(remote.check(self.base + "/doc.md#caff%C3%A8")["status"], "HTTP_VERIFIED")

    def test_request_budget_does_not_claim_success(self):
        remote = links.HTTPChecks(max_requests=1)
        self.assertEqual(remote.check(self.base + "/doc")["status"], "HTTP_VERIFIED")
        self.assertEqual(remote.check(self.base + "/doc.md")["status"], "HTTP_NOT_CHECKED")
        self.assertEqual(remote.requests, 1)

    def test_network_failure_stays_unavailable(self):
        def unavailable(*args, **kwargs):
            raise OSError("synthetic network outage")
        remote = links.HTTPChecks(opener=unavailable)
        self.assertEqual(remote.check("https://example.invalid/a")["status"], "HTTP_UNAVAILABLE")

    def test_cli_writes_receipt_and_strict_unverified_is_opt_in(self):
        self.record([{"url": self.base + "/doc"}])
        output = self.root / "receipt.json"
        with redirect_stdout(io.StringIO()):
            code = links.main(["--root", str(self.root), "--no-markdown", "--output", str(output)])
        self.assertEqual(code, 0)
        saved = json.loads(output.read_text())
        self.assertEqual(saved["summary"]["unverified"], 1)
        with redirect_stdout(io.StringIO()):
            code = links.main(["--root", str(self.root), "--no-markdown", "--strict-unverified"])
        self.assertEqual(code, 1)
        with redirect_stdout(io.StringIO()):
            code = links.main(["--root", str(self.root), "--no-markdown", "--remote", "--max-requests", "1"])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
