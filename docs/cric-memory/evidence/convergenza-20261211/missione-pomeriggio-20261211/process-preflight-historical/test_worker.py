import datetime as dt
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid

import worker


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
        self.parent_assignee = None
        self.issue = {
            "id": self.issue_id, "identifier": "AND-TEST", "companyId": worker.COMPANY,
            "projectId": worker.PROJECT, "parentId": worker.PARENT, "assigneeAgentId": self.agent_id,
            "status": "todo", "blocks": [], "blockedBy": [],
        }
        self.run = {
            "id": self.run_id, "agentId": self.agent_id, "status": "running",
            "invocationSource": "assignment", "contextSnapshot": {"issueId": self.issue_id},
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
            case "GET", path if path == f"/api/issues/{worker.PARENT}":
                return {"status": "backlog", "assigneeAgentId": self.parent_assignee, "assigneeUserId": None}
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
        self.assertEqual(fixture.calls[-1], ("GET", fixture.route))
        self.assertEqual(result["statusBeforeExit"], "done")
        self.assertEqual(result["providerInferenceRequests"], 0)
        self.assertEqual(json.loads((fixture.folder / "result.json").read_bytes()), result)

    def test_late_wake_after_terminal_performs_no_writes(self):
        fixture = self.fixture
        fixture.deliver()
        initial = fixture.calls.copy()
        self.assertEqual(fixture.deliver()["outcome"], "already_settled")
        self.assertEqual(fixture.calls[len(initial):], [("GET", fixture.route)])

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

    def test_wake_eligible_parent_prevents_terminal_mutation(self):
        fixture = self.fixture
        fixture.parent_assignee = str(uuid.uuid4())
        with self.assertRaisesRegex(RuntimeError, "parent became wake-eligible"):
            fixture.deliver()
        self.assertNotIn(("PATCH", fixture.route), fixture.writes())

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


if __name__ == "__main__":
    unittest.main()
