"""Offline independent review of the exported assignment-only controller.

The three reproductions assert observations in the candidate reviewed here.
They must be inverted into regression expectations when reviewed fixes arrive.
"""
import contextlib
from concurrent.futures import ThreadPoolExecutor
import copy
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / "export" / "scheduler-candidate"
sys.path.insert(0, str(CANDIDATE))

import native_terminal_control as control
import native_terminal_probe as worker
from native_catalog_probe import once
from assignment_wake import has_live_runs


class Fixture:
    def __init__(self, path):
        self.path = path
        self.before = {"adapterConfig": {"command": "ordinary-runner"},
                       "runtimeConfig": {"heartbeat": {"wakeOnDemand": False}}, "budgetMonthlyCents": 9}
        self.wanted = {"adapterConfig": {"command": "deterministic-worker"},
                       "runtimeConfig": {"heartbeat": {"wakeOnDemand": True}}}
        self.agent = {**copy.deepcopy(self.before), **copy.deepcopy(self.wanted), "status": "idle"}
        self.run = {"id": "run-one", "issueId": control.ISSUE, "status": "succeeded", "finishedAt": "fixture",
                    "invocationSource": "automation", "contextSnapshot": {"source": "issue.assigned_work_invariant"},
                    "usageJson": {"costUsdExact": "0.000000000", "accountingReceiptId": "fixture"}}
        self.issue = {"identifier": "AND-291", "status": "done", "assigneeAgentId": control.AGENT}
        self.receipt = {"runId": self.run["id"], "statusBeforeExit": "done", "artifactReadBack": True,
                        "providerInferenceRequests": 0, "documentId": "doc"}
        for name, value in [("handoff-intent", {"before": self.before, "beforeRunIds": []}),
                            ("configuration-intent", self.wanted), ("result", self.receipt),
                            ("handoff-candidate", {"evidence": "fixture"})]:
            (path / (name + ".json")).write_text(json.dumps(value))
        self.run["resultJson"] = {"summary": control.sha(path / "result.json")}
        self.wakes = []
        self.read_count = 0
        self.on_agent_read = lambda: None
        self.restores = []

    def current_agent(self):
        self.on_agent_read()
        return copy.deepcopy(self.agent)

    def diagnostics(self):
        self.read_count += 1
        return {"truncated": False, "wakeRequestCount": len(self.wakes), "events": copy.deepcopy(self.wakes)}

    def request(self, route, payload=None, method="GET"):
        if route == "agents/" + control.AGENT and method == "PATCH":
            self.restores.append([w["status"] for w in self.wakes])
            self.agent.update(copy.deepcopy(payload))
            return self.agent
        if method != "GET":
            raise AssertionError((route, method))
        if route == "issues/" + control.ISSUE:
            return self.issue
        if route == "heartbeat-runs/" + self.run["id"]:
            return self.run
        if route.endswith("/documents/" + worker.DOCUMENT):
            return {"id": "doc", "body": control.sha(self.path / "handoff-candidate.json")}
        raise AssertionError(route)

    def reconcile(self):
        with contextlib.ExitStack() as stack:
            for name, replacement in {
                "HERE": self.path, "read": lambda name: json.loads((self.path / name).read_bytes()),
                "current_agent": self.current_agent, "get_runs": lambda: [copy.deepcopy(self.run)],
                "wake_diagnostics": self.diagnostics, "req": self.request
            }.items():
                stack.enter_context(patch.object(control, name, replacement))
            stack.enter_context(patch.object(control.time, "sleep", return_value=None))
            with contextlib.redirect_stdout(io.StringIO()):
                control.reconcile()


class IndependentReview(unittest.TestCase):
    def test_deferred_after_last_sample_survives_restore_and_success_receipt(self):
        with tempfile.TemporaryDirectory() as folder:
            fx = Fixture(Path(folder))
            def deferred_between_reads_and_restore():
                if fx.read_count == 2 and not fx.wakes:
                    fx.wakes.append({"kind": "wake_request", "status": "deferred_issue_execution"})
            fx.on_agent_read = deferred_between_reads_and_restore
            fx.reconcile()
            self.assertEqual(fx.restores, [["deferred_issue_execution"]])
            receipt = json.loads((fx.path / "coordinator-receipt.json").read_bytes())
            self.assertTrue(receipt["agentConfigurationRestored"])
            self.assertTrue(receipt["coordinatorReadBackVerified"])
            self.assertEqual(fx.read_count, 2)

    def test_missing_result_rejected_only_after_ordinary_binding_restored(self):
        with tempfile.TemporaryDirectory() as folder:
            fx = Fixture(Path(folder))
            (fx.path / "result.json").unlink()
            with self.assertRaises(FileNotFoundError):
                fx.reconcile()
            self.assertEqual(fx.agent["adapterConfig"], fx.before["adapterConfig"])
            self.assertEqual(fx.restores, [[]])
            self.assertFalse((fx.path / "coordinator-receipt.json").exists())

    def test_unknown_or_missing_run_status_does_not_hold_binding(self):
        self.assertFalse(has_live_runs([{"status": "unrecognized-future-status"}]))
        self.assertFalse(has_live_runs([{}]))

    def test_claim_has_a_single_winner_across_32_simultaneous_local_writers(self):
        with tempfile.TemporaryDirectory() as folder:
            destination = Path(folder) / "claimed.json"
            barrier = threading.Barrier(32)
            def claim(i):
                barrier.wait(timeout=10)
                try:
                    once(destination, {"id": i})
                except FileExistsError:
                    return None
                return i
            with ThreadPoolExecutor(32) as pool:
                winners = [i for i in pool.map(claim, range(32)) if i is not None]
            self.assertEqual(winners, [json.loads(destination.read_bytes())["id"]])

    def test_worker_refuses_to_emit_completion_when_done_readback_contradicts_patch(self):
        metadata = json.loads((CANDIDATE / "observed-wakes.json").read_bytes())["terminalRuns"][0]
        run = {**metadata, "status": "running"}
        contract = {"issueId": worker.ISSUE, "agentId": worker.AGENT,
                    "previousRunId": run["contextSnapshot"]["previousRunId"],
                    "baseline": control.BASELINE, "package": {}, "expiresAt": "2099-12-11T00:00:00Z"}
        issue = {"status": "in_progress", "identifier": "AND-291", "assigneeAgentId": worker.AGENT}
        doc = {}
        def read_native(route, _):
            if route.endswith(run["id"]):
                return run
            if route == worker.BASELINE_282:
                return {"id": control.BASELINE["nativeDocumentId"], "latestRevisionId": control.BASELINE["nativeRevisionId"]}
            if route.endswith("/runtime-preflight"):
                return {"id": control.BASELINE["catalogDocumentId"]}
            if route.endswith("/" + worker.DOCUMENT):
                return doc
            return issue
        def write_native(method, _, payload, _headers, _status):
            if method == "PUT":
                doc.update(id="doc", body=payload["body"])
                return doc
            return {"status": "done"}
        with tempfile.TemporaryDirectory() as folder, contextlib.ExitStack() as stack:
            path = Path(folder)
            (path / "handoff-contract.json").write_text(json.dumps(contract))
            stack.enter_context(patch.object(worker, "HERE", path))
            stack.enter_context(patch.object(worker, "read_native", read_native))
            stack.enter_context(patch.object(worker, "write_native", write_native))
            stack.enter_context(patch.object(worker, "transport_mode", return_value="model"))
            stack.enter_context(patch.object(sys, "argv", ["worker", "exec"]))
            stack.enter_context(patch.dict(os.environ, {"PAPERCLIP_AGENT_ID": worker.AGENT,
                                 "PAPERCLIP_RUN_ID": run["id"], "PAPERCLIP_API_KEY": "fixture"}))
            with self.assertRaisesRegex(RuntimeError, "terminal disposition was not saved"):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    worker.main()
            self.assertEqual(out.getvalue(), "")
            self.assertTrue((path / "claimed.json").exists())
            self.assertFalse((path / "result.json").exists())


if __name__ == "__main__":
    unittest.main()
