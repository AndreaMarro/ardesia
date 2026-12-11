import copy
import datetime as dt
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from assignment_wake import has_live_runs, has_pending_wakes, is_initial_assignment_run
import native_terminal_control as control
import native_terminal_probe as worker


FIXTURE = json.loads(Path(__file__).with_name("observed-wakes.json").read_bytes())
INITIAL, RETRY, MANUAL = FIXTURE["terminalRuns"]
CONTRACT = {
    "agentId": INITIAL["agentId"], "issueId": INITIAL["issueId"],
    "previousRunId": INITIAL["contextSnapshot"]["previousRunId"],
}


class AssignmentWakeTests(unittest.TestCase):
    def test_observed_assignment_metadata_admits_only_the_running_attempt(self):
        self.assertTrue(is_initial_assignment_run({**INITIAL, "status": "running"}, CONTRACT))
        self.assertFalse(is_initial_assignment_run(INITIAL, CONTRACT))

    def test_observed_manual_and_recovery_metadata_are_rejected(self):
        for run in (RETRY, MANUAL):
            with self.subTest(run=run["id"]):
                self.assertFalse(is_initial_assignment_run({**run, "status": "running"}, CONTRACT))

    def test_stale_contract_or_wrong_issue_cannot_claim(self):
        current = {**INITIAL, "status": "running"}
        self.assertFalse(is_initial_assignment_run(current, {**CONTRACT, "previousRunId": MANUAL["id"]}))
        self.assertFalse(is_initial_assignment_run(current, {**CONTRACT, "issueId": "foreign"}))

    def test_real_settled_wakes_pass_and_deferred_wakes_do_not(self):
        settled = FIXTURE["wakeDiagnostics"]
        self.assertFalse(has_pending_wakes(settled))
        for status in ("deferred_issue_execution", "scheduled_retry", "claimed"):
            with self.subTest(status=status):
                modified = copy.deepcopy(settled)
                modified["events"][0]["status"] = status
                self.assertTrue(has_pending_wakes(modified))
        self.assertTrue(has_pending_wakes({**settled, "truncated": True}))
        self.assertTrue(has_pending_wakes({**settled, "wakeRequestCount": 8}))
        self.assertTrue(has_live_runs([{"status": "scheduled_retry"}]))

    def test_start_stages_command_and_wake_before_the_only_dispatch_trigger(self):
        calls = []
        issue = {"identifier": "AND-291", "status": "done", "projectId": control.PROJECT,
                 "assigneeAgentId": control.AGENT, "assigneeUserId": None}
        agent = {"status": "idle", "adapterType": "codex_local", "companyId": control.COMPANY,
                 "budgetMonthlyCents": 25,
                 "adapterConfig": {"model": "gpt-6-luna", "modelReasoningEffort": "medium"},
                 "runtimeConfig": {"heartbeat": {"enabled": False, "wakeOnDemand": False, "maxConcurrentRuns": 1}}}
        prior = {**INITIAL, "finishedAt": "2026-12-11T13:03:46Z"}

        def fake_req(path, payload=None, method="GET"):
            if method == "PATCH" and path.startswith("agents/"):
                agent.update(copy.deepcopy(payload))
                calls.append(("stage", tuple(payload)))
                return copy.deepcopy(agent)
            if method == "PATCH":
                self.assertEqual(payload, {"status": "in_progress"})
                self.assertTrue(agent["runtimeConfig"]["heartbeat"]["wakeOnDemand"])
                self.assertTrue(agent["adapterConfig"]["command"].endswith("native_terminal_probe.py"))
                calls.append(("assignment", path))
                return {**issue, **payload}
            self.assertEqual(method, "GET")
            return issue

        with tempfile.TemporaryDirectory() as folder, patch.object(control, "HERE", Path(folder)), \
                patch.object(control, "sha", return_value="fixed-pin"), patch.object(control, "req", fake_req), \
                patch.object(control, "current_agent", return_value=copy.deepcopy(agent)), \
                patch.object(control, "get_runs", return_value=[prior]), \
                patch.object(control, "now", return_value=dt.datetime.fromisoformat("2026-12-11T14:09:00+01:00")), \
                patch.object(control, "wake_diagnostics", return_value=FIXTURE["wakeDiagnostics"]):
            control.start()
            self.assertEqual([name for name, _ in calls], ["stage", "stage", "assignment"])
            journal = json.loads((Path(folder) / "dispatch-intent.json").read_bytes())
            self.assertEqual(journal["source"], "issue.assigned_work_invariant")

    def test_reconciler_keeps_binding_when_delayed_wake_is_visible(self):
        pending = copy.deepcopy(FIXTURE["wakeDiagnostics"])
        pending["events"][0]["status"] = "deferred_issue_execution"
        with tempfile.TemporaryDirectory() as folder, patch.object(control, "HERE", Path(folder)), \
                patch.object(control, "read", return_value={"before": {}, "beforeRunIds": []}), \
                patch.object(control, "get_runs", return_value=[INITIAL]), \
                patch.object(control, "wake_diagnostics", return_value=pending), \
                patch.object(control.time, "monotonic", side_effect=[0, 100]), patch.object(control, "req") as req:
            with self.assertRaisesRegex(RuntimeError, "keep the isolated binding"):
                control.reconcile()
            req.assert_not_called()

    def test_worker_verifies_document_and_terminal_state_before_emission(self):
        running = {**INITIAL, "status": "running"}
        writes = []
        doc_id = "fixture-native-document"
        pinned = control.BASELINE
        issue = {"status": "in_progress", "assigneeAgentId": worker.AGENT, "identifier": "AND-291"}
        document = {}

        def fake_read(path, _headers):
            if "/heartbeat-runs/" in path:
                return running
            if path == worker.BASELINE_282:
                return {"id": pinned["nativeDocumentId"], "latestRevisionId": pinned["nativeRevisionId"]}
            if path.endswith("/runtime-preflight"):
                return {"id": pinned["catalogDocumentId"]}
            if path.endswith("/" + worker.DOCUMENT):
                writes.append("document_read_back")
                return document
            return issue

        def fake_write(method, _path, payload, _headers, _status):
            if method == "PUT":
                document.update({"id": doc_id, "body": payload["body"]})
                writes.append("document_written")
                return document
            self.assertEqual(payload, {"status": "done"})
            writes.append("terminal_written")
            issue.update(payload)
            return issue

        contract = {**CONTRACT, "baseline": pinned, "package": {}, "expiresAt": "2099-12-11T23:59:59+01:00"}
        env = {"PAPERCLIP_RUN_ID": running["id"], "PAPERCLIP_AGENT_ID": worker.AGENT,
               "PAPERCLIP_API_KEY": "fixture-local-key"}
        with tempfile.TemporaryDirectory() as folder, patch.object(worker, "HERE", Path(folder)), \
                patch.object(worker, "read_native", fake_read), patch.object(worker, "write_native", fake_write), \
                patch.object(worker, "transport_mode", return_value="model"), patch.dict(os.environ, env), \
                patch.object(sys, "argv", ["worker", "exec"]), patch("builtins.print") as emitted:
            (Path(folder) / "handoff-contract.json").write_text(json.dumps(contract))
            worker.main()
            self.assertEqual(writes, ["document_written", "document_read_back", "terminal_written"])
            self.assertEqual(issue["status"], "done")
            receipt = json.loads((Path(folder) / "result.json").read_bytes())
            self.assertEqual(receipt["providerInferenceRequests"], 0)
            self.assertEqual(receipt["statusBeforeExit"], "done")
            self.assertEqual(json.loads(emitted.call_args_list[-1].args[0])["type"], "turn.completed")


if __name__ == "__main__":
    unittest.main()
