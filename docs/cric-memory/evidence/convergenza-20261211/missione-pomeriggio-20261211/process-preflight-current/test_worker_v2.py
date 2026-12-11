import datetime as dt
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import uuid

import worker_v2 as worker


PROOF = Path(__file__).resolve().parents[1] / "diary-migration" / "hosted-proof"
PREVIEW = "dpl_ASLsXMPX2sYEVUnxSadX4umG6fZE"
SOURCE = "04043e590496cd072a81ea57d34317e1be5b9c31"


class Fixture:
    def __init__(self, folder):
        self.folder = folder
        self.run_id = str(uuid.uuid4())
        self.agent_id = str(uuid.uuid4())
        self.issue_id = str(uuid.uuid4())
        self.document_id = str(uuid.uuid4())
        self.route = f"/api/issues/{self.issue_id}"
        self.document_route = f"{self.route}/documents/{worker.DOCUMENT}"
        self.calls = []
        self.document = None
        self.reject_readback = False
        self.issue = {
            "id": self.issue_id, "identifier": "AND-TEST", "companyId": worker.COMPANY,
            "projectId": worker.PROJECT, "parentId": None, "assigneeAgentId": self.agent_id,
            "status": "todo", "blocks": [], "blockedBy": [], "visibility": "private", "scope": "board",
        }
        self.run = {
            "id": self.run_id, "agentId": self.agent_id, "status": "running",
            "companyId": worker.COMPANY, "issueId": self.issue_id, "triggerDetail": "system",
            "wakeupRequestId": str(uuid.uuid4()), "continuationAttempt": 0, "invocationSource": "assignment",
            "contextSnapshot": {
                "issueId": self.issue_id, "taskId": self.issue_id, "source": "issue.update",
                "wakeSource": "assignment", "wakeTriggerDetail": "system", "triggeredBy": "board",
                "wakeReason": "issue_assigned", "executionIdentityRunId": self.run_id, "projectId": worker.PROJECT,
                "executionContinuation": {"issueId": self.issue_id, "companyId": worker.COMPANY,
                                          "trigger": {"reason": "issue_assigned", "sourceRunId": None}},
                "paperclipWake": {"reason": "issue_assigned", "issue": {"id": self.issue_id}, "sourceRunId": None},
            },
        }
        self.tree = {
            "nodeCount": 1, "omittedUnauthorizedNodeCount": 0, "edges": [],
            "truncatedSections": {"nodes": False, "depth": False, "blockers": False},
        }
        self.wake = {
            "wakeRequestCount": 1, "truncatedSections": {"wakeRequests": False},
            "events": [{"kind": "wake_request", "agentId": self.agent_id, "runId": self.run_id,
                        "reason": "issue_assigned", "status": "claimed", "source": "assignment",
                        "coalescedCount": 0, "claimedAt": "2026-12-11T13:00:00Z"}],
        }
        self.env = {
            "PAPERCLIP_RUN_ID": self.run_id, "PAPERCLIP_AGENT_ID": self.agent_id,
            "PAPERCLIP_API_KEY": "fixture",
        }
        for name in worker.FILES:
            shutil.copyfile(PROOF / name, folder / name)
        self.contract = {
            "agentID": self.agent_id, "issueID": self.issue_id, "issueIdentifier": "AND-TEST",
            "sourceSHA": SOURCE, "previewID": PREVIEW, "maxProviderUSD": "0",
            "expiresAt": (dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=5)).isoformat(),
            "receipts": {name: worker.digest((folder / name).read_bytes()) for name in worker.FILES},
        }
        self.write_contract()

    def write_contract(self):
        raw = worker.encode(self.contract)
        (self.folder / "contract.json").write_bytes(raw)
        self.pin = worker.digest(raw)

    def native(self, key, run, method, path, body):
        self.calls.append((method, path))
        assert key == self.env["PAPERCLIP_API_KEY"] and run == self.run_id
        match method, path:
            case "GET", path if path == self.route:
                return self.issue.copy()
            case "GET", path if path == f"/api/heartbeat-runs/{self.run_id}":
                return self.run.copy()
            case "GET", path if path == self.route + "/diagnostics/subtree":
                return self.tree.copy()
            case "GET", path if path == self.route + "/diagnostics/wakes":
                return self.wake.copy()
            case "POST", path if path == self.route + "/checkout":
                assert body == {"agentId": self.agent_id, "expectedStatuses": ["todo", "in_progress"]}
                self.issue.update(status="in_progress", checkoutRunId=self.run_id)
                return self.issue.copy()
            case "PUT", path if path == self.document_route:
                assert body["baseRevisionId"] is None
                self.document = {**body, "id": self.document_id}
                return self.document.copy()
            case "GET", path if path == self.document_route:
                return {**self.document, "body": "changed"} if self.reject_readback else self.document.copy()
            case "PATCH", path if path == self.route:
                assert self.document and self.issue["checkoutRunId"] == self.run_id and body == {"status": "done"}
                assert not (self.folder / "result.json").exists()
                self.issue["status"] = "done"
                return self.issue.copy()
        raise AssertionError((method, path))

    def deliver(self):
        return worker.run_worker(self.folder, self.pin, self.env, self.native)

    def writes(self):
        return [(method, path) for method, path in self.calls if method != "GET"]


class WorkerTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.fixture = Fixture(Path(temporary.name))

    def test_delivery_readback_and_terminal_before_result(self):
        fixture = self.fixture
        result = fixture.deliver()
        self.assertEqual(fixture.writes(), [
            ("POST", fixture.route + "/checkout"), ("PUT", fixture.document_route), ("PATCH", fixture.route),
        ])
        self.assertEqual(fixture.calls[-2:], [("GET", fixture.route), ("GET", fixture.route + "/diagnostics/subtree")])
        self.assertEqual(result["statusBeforeExit"], "done")
        self.assertEqual(result["providerInferenceRequests"], 0)
        self.assertEqual(json.loads((fixture.folder / "result.json").read_bytes()), result)

    def test_late_wake_after_terminal_performs_no_writes(self):
        fixture = self.fixture
        fixture.deliver()
        initial = fixture.calls.copy()
        self.assertEqual(fixture.deliver()["outcome"], "already_settled")
        self.assertEqual(fixture.calls[len(initial):],
                         [("GET", fixture.route), ("GET", fixture.route + "/diagnostics/subtree")])

    def test_second_same_ticket_claim_fails_before_network_mutation(self):
        fixture = self.fixture
        worker.write_once(fixture.folder / "claim.json", {"prior": str(uuid.uuid4())})
        with self.assertRaises(FileExistsError):
            fixture.deliver()
        self.assertEqual(fixture.writes(), [])

    def test_denies_non_assignment_run(self):
        fixture = self.fixture
        fixture.run["invocationSource"] = "automation"
        with self.assertRaisesRegex(RuntimeError, "wake source"):
            fixture.deliver()
        self.assertEqual(fixture.writes(), [])

    def test_refuses_bad_receipt_pin_before_checkout(self):
        fixture = self.fixture
        (fixture.folder / worker.FILES[0]).write_text("{}")
        with self.assertRaisesRegex(RuntimeError, "receipt pin"):
            fixture.deliver()
        self.assertEqual(fixture.writes(), [])

    def test_stop_and_expired_contract_prevent_any_http(self):
        fixture = self.fixture
        stop = fixture.folder / "STOP"
        stop.touch()
        with self.assertRaisesRegex(RuntimeError, "operator stop"):
            fixture.deliver()
        stop.unlink()
        fixture.contract["expiresAt"] = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=1)).isoformat()
        fixture.write_contract()
        with self.assertRaisesRegex(RuntimeError, "expired"):
            fixture.deliver()
        self.assertEqual(fixture.calls, [])

    def test_bad_readback_cannot_close_ticket(self):
        fixture = self.fixture
        fixture.reject_readback = True
        with self.assertRaisesRegex(RuntimeError, "readback"):
            fixture.deliver()
        self.assertNotIn(("PATCH", fixture.route), fixture.writes())
        self.assertFalse((fixture.folder / "result.json").exists())

    def test_parent_prevents_any_mutation(self):
        fixture = self.fixture
        fixture.issue["parentId"] = str(uuid.uuid4())
        with self.assertRaisesRegex(RuntimeError, "issue scope"):
            fixture.deliver()
        self.assertEqual(fixture.writes(), [])

    def test_conflicting_native_issue_identity_prevents_claim(self):
        fixture = self.fixture
        fixture.run["contextSnapshot"]["taskId"] = str(uuid.uuid4())
        with self.assertRaisesRegex(RuntimeError, "identities disagree"):
            fixture.deliver()
        self.assertEqual(fixture.writes(), [])
        self.assertFalse((fixture.folder / "claim.json").exists())

    def test_rejects_retry_defer_manual_or_recovery_markers_even_on_assignment(self):
        fixture = self.fixture
        ctx = fixture.run["contextSnapshot"]
        for bag, marker in ((fixture.run, "scheduledRetryAttempt"), (ctx, "deferredByRun"),
                            (ctx, "manualWake"), (ctx["paperclipWake"], "dispositionRepair"),
                            (ctx["executionContinuation"]["trigger"], "sourceRunId")):
            with self.subTest(marker=marker):
                prior = bag.get(marker)
                bag[marker] = "unexpected"
                with self.assertRaisesRegex(RuntimeError, "retry, defer"):
                    fixture.deliver()
                bag[marker] = prior
        self.assertEqual(fixture.writes(), [])
        self.assertFalse((fixture.folder / "claim.json").exists())

    def test_rejects_coalesced_and_prior_wakes(self):
        fixture = self.fixture
        fixture.wake["events"][0]["coalescedCount"] = 1
        with self.assertRaisesRegex(RuntimeError, "coalesced"):
            fixture.deliver()
        fixture.wake["events"][0]["coalescedCount"] = 0
        fixture.wake["wakeRequestCount"] = 2
        with self.assertRaisesRegex(RuntimeError, "history"):
            fixture.deliver()
        self.assertEqual(fixture.writes(), [])

    def test_rejects_hidden_children_and_incoming_outgoing_dependencies(self):
        fixture = self.fixture
        fixture.tree["omittedUnauthorizedNodeCount"] = 1
        with self.assertRaisesRegex(RuntimeError, "graph data"):
            fixture.deliver()
        fixture.tree["omittedUnauthorizedNodeCount"] = 0
        for field in ("blocks", "blockedBy"):
            with self.subTest(field=field):
                fixture.issue[field] = [{"id": str(uuid.uuid4())}]
                with self.assertRaisesRegex(RuntimeError, "issue scope"):
                    fixture.deliver()
                fixture.issue[field] = []
        self.assertEqual(fixture.writes(), [])

    def test_error_output_never_exports_environment_values(self):
        target = Path(worker.__file__).resolve()
        secret = "ENV_VALUE_NOT_FOR_STDOUT"
        isolated = subprocess.run([sys.executable, "-I", "-S", str(target), "badpin"],
                                  env={**os.environ, "OPENAI_API_KEY": secret},
                                  text=True, capture_output=True, check=False)
        self.assertEqual(isolated.returncode, 2)
        self.assertNotIn(secret, isolated.stdout + isolated.stderr)

    def test_audit_hook_denies_external_socket_and_exec(self):
        candidate = Path(worker.__file__).resolve()
        script = """
import runpy, socket, subprocess, sys
ns = runpy.run_path(sys.argv[1])
sys.addaudithook(ns["guard"])
operations = (
    lambda: socket.create_connection(("198.51.100.1", 443), timeout=1),
    lambda: socket.create_connection(("127.0.0.1", 1), timeout=1),
    lambda: socket.gethostbyname("local.invalid"),
    lambda: socket.socket(socket.AF_INET, socket.SOCK_DGRAM),
    lambda: subprocess.run(["/usr/bin/true"]),
)
for operation in operations:
    try:
        operation()
    except PermissionError:
        continue
    raise SystemExit(4)
"""
        checked = subprocess.run([sys.executable, "-I", "-S", "-c", script, str(candidate)],
                                 text=True, capture_output=True, check=False)
        self.assertEqual(checked.returncode, 0, checked.stderr)

    def test_isolated_worker_round_trips_real_loopback_http(self):
        fixture = self.fixture

        class FakePaperclip(BaseHTTPRequestHandler):
            def dispatch(self):
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length)) if length else None
                assert self.headers["Origin"] == f"http://{worker.HOST}:{worker.PORT}"
                payload = worker.encode(fixture.native(
                    self.headers["Authorization"].removeprefix("Bearer "),
                    self.headers["X-Paperclip-Run-Id"], self.command, self.path, body,
                ))
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            do_GET = do_POST = do_PUT = do_PATCH = dispatch

            def log_message(self, _format, *_args):
                pass

        try:
            server = ThreadingHTTPServer((worker.HOST, worker.PORT), FakePaperclip)
        except OSError:
            self.skipTest("local test port is already in use")
        server_thread = threading.Thread(target=server.serve_forever)
        server_thread.start()
        try:
            entry = fixture.folder / "worker.py"
            shutil.copyfile(worker.__file__, entry)
            completed = subprocess.run([sys.executable, "-I", "-S", str(entry), fixture.pin],
                                       env={**os.environ, **fixture.env}, text=True,
                                       capture_output=True, timeout=15, check=False)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertEqual(json.loads(completed.stdout)["outcome"], "delivered")
            self.assertEqual(fixture.calls[-2:],
                             [("GET", fixture.route), ("GET", fixture.route + "/diagnostics/subtree")])
            self.assertEqual(fixture.issue["status"], "done")
        finally:
            server.shutdown()
            server.server_close()
            server_thread.join()


if __name__ == "__main__":
    unittest.main()
