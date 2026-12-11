"""Offline composition tests. Scripted boundaries, real public-PDF ZIP; zero network."""
from __future__ import annotations

import copy
import datetime as dt
import json
from pathlib import Path
import shutil
import tempfile
import subprocess
import sys
import unittest

import bounded_runner as br
import delivery_contract as dc
import model_entrypoint as me
from input_broker import Broker, PDF_SHA256
import pilot_profile as pp
from transport_argv import transport_mode

HERE = Path(__file__).resolve().parent
FIXTURE = HERE.parent / "handoff-v4-20261211/offline-probe-fixture.json"
AT = dt.datetime.fromisoformat("2026-12-11T03:03:00+01:00")
FIXED_ISSUE = "00000000-0000-0000-0000-000000000004"
pp.bind_assignment({"producerAgentId": pp.PRODUCER, "reportIssueId": FIXED_ISSUE,
                    "workMode": "model_report"})
br.configure_profile(pp.ROLE)


def write(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


class Native:
    """Explicit fake native API; mutations touch only this in-memory fixture."""
    def __init__(self, snapshot, root):
        self.snapshot = snapshot
        self.run, self.task, self.gate = (snapshot[k] for k in ("run", "reportIssue", "finalGate"))
        self.agent = {"id": pp.PRODUCER, "adapterType": "codex_local",
            "adapterConfig": {"command": str(root / "model_entrypoint.py"), "cwd": str(root), "model": br.MODEL},
            "runtimeConfig": {"heartbeat": {"enabled": False, "wakeOnDemand": True, "maxConcurrentRuns": 1}}}
        self.document, self.calls, self.patch_error = None, [], None
        self.overview = {"companyId": self.run["companyId"], "activeIncidents": [],
            "policies": [{"scopeType": scope, "scopeId": ident, "isActive": True,
                "metric": "billed_cents", "status": "ok", "hardStopEnabled": True,
                "unpricedUsagePolicy": "block", "unpricedEventCount": 0,
                "pendingRunCount": 3, "paused": False, "remainingAmount": amount}
                for scope, ident, amount in (("company", self.run["companyId"], 800),
                    ("project", self.run["contextSnapshot"]["projectId"], 600), ("agent", pp.PRODUCER, 50))]}

    def get_budget_or_run(self, path):
        return copy.deepcopy(self.overview if path.endswith("/budgets/overview") else self.run)

    def request(self, method, path, body=None, acceptable=(200,)):
        self.calls.append((method, path, copy.deepcopy(body)))
        if path.endswith("/documents/report"):
            if method == "GET":
                status, value = (200, self.document) if self.document else (404, {"error": "fixture absent"})
            elif method == "PUT":
                if self.document:
                    status, value = 409, {"error": "fixture conflict"}
                else:
                    self.document = {"id": "00000000-0000-0000-0000-000000000010",
                        "latestRevisionId": "00000000-0000-0000-0000-000000000011",
                        "issueId": self.task["id"], "companyId": self.task["companyId"],
                        "key": "report", "format": "markdown", "lockedAt": None, "body": body["body"]}
                    status, value = 201, self.document
            else:
                raise AssertionError("unapproved fixture operation")
        elif method == "PATCH" and path.endswith(self.task["id"]):
            self.assert_patch(body)
            if self.patch_error:
                error, self.patch_error = self.patch_error, None
                if callable(error):
                    error(self)
                else:
                    raise error
            self.task["status"] = "done"
            status, value = 200, self.task
        elif method == "GET":
            values = {"/api/heartbeat-runs/" + self.run["id"]: self.run,
                      "/api/issues/" + self.task["id"]: self.task,
                      "/api/issues/" + self.gate["id"]: self.gate,
                      "/api/agents/" + pp.PRODUCER: self.agent}
            status, value = 200, values[path]
        else:
            raise AssertionError("unapproved fixture path")
        if status not in acceptable:
            raise RuntimeError("fixture HTTP " + str(status))
        return status, copy.deepcopy(value)

    @staticmethod
    def assert_patch(body):
        assert set(body) == {"status", "comment", "commentClientRequestId"} and body["status"] == "done"


class Provider:
    """Scripted responses; no SDK, key or network request exists."""
    def __init__(self):
        self.posts, self.gets, self.after, self.mutate = [], [], None, None

    def __call__(self, method, path, body=None):
        if method == "GET":
            self.gets.append(path)
            return {"data": [{"id": br.MODEL}]}, {"httpStatus": 200}
        self.posts.append(copy.deepcopy(body))
        n = len(self.posts)
        if body["tool_choice"] == "none":
            text = "Rapporto puramente simulato per test offline, non una inferenza. " * 9
            output = [{"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": text}]}]
        else:
            args = {k: v["enum"][0] for k, v in body["tools"][0]["parameters"]["properties"].items()}
            output = [{"type": "function_call", "id": "fc_fixture_" + str(n),
                       "call_id": "call_fixture_" + str(n), "name": "read_text", "arguments": json.dumps(args)}]
        response = {"id": "resp_fixture_" + str(n), "model": br.MODEL, "service_tier": "default",
            "status": "completed", "usage": {"input_tokens": 100,
                "input_tokens_details": {"cached_tokens": 10, "cache_write_tokens": 20}, "output_tokens": 40},
            "output": output}
        if self.mutate:
            self.mutate(response, n)
        if self.after:
            self.after(n)
        return response, {"httpStatus": 200, "requestId": "req_fixture_" + str(n)}


class ModelReportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "harness-v2" / "model-report-v4"
        self.root.mkdir(parents=True)
        for name in set(me.CODE_FILES) | {"inputs.zip", "input-manifest.json", "source-release-receipt.json"}:
            shutil.copyfile(HERE / name, self.root / name)
        fixture = json.loads(FIXTURE.read_text())
        self.c, s = fixture["contract"], fixture["snapshot"]
        self.c.update(workMode="model_report", producerAgentId=pp.PRODUCER,
                      reportTitle="Rapporto · controverifica estratto C2",
                      inputManifestSHA256=br.sha((self.root / "input-manifest.json").read_bytes()),
                      entrypointSHA256=br.sha((self.root / "model_entrypoint.py").read_bytes()))
        s["reportIssue"].update(assigneeAgentId=pp.PRODUCER, title=self.c["reportTitle"])
        s["run"]["agentId"] = pp.PRODUCER
        self.run_id = s["run"]["id"]
        spec = read_json(self.root / "input-manifest.json")
        self.config = {"schema": "cric.readonly-swarm.v2", "pilot_id": "offline-c2-only",
            "company_id": self.c["companyId"], "project_id": self.c["projectId"],
            "agent_id": pp.PRODUCER, "issue_id": self.c["reportIssueId"], "task": pp.ROLE,
            "archive": str(self.root / "inputs.zip"), "manifest": str(self.root / "input-manifest.json"),
            "archive_sha256": br.sha((self.root / "inputs.zip").read_bytes()),
            "manifest_sha256": self.c["inputManifestSHA256"], "expires_at": self.c["expiresAt"],
            "read_plan": spec["readPlans"][pp.ROLE]}
        self.binding = {"schema": "cric.model-report-binding.v4", "dispatchAuthorized": True,
            "contractSHA256": dc.digest(self.c), "configSHA256": dc.digest(self.config),
            "codeSHA256": {name: br.sha((self.root / name).read_bytes()) for name in me.CODE_FILES}}
        root_review = {"notice": "OFFLINE FIXTURE ONLY, no native operation authorized",
            "decision": "APPROVED_FOR_SINGLE_MODEL_REPORT", "recordedAt": AT.isoformat(),
            "contractSHA256": self.binding["contractSHA256"], "configSHA256": self.binding["configSHA256"],
            "codeSHA256": self.binding["codeSHA256"], "inputManifestSHA256": self.c["inputManifestSHA256"],
            "maxProviderUsd": "0.05"}
        write(self.root / "root-model-review.json", root_review)
        self.binding["rootReviewSHA256"] = br.sha((self.root / "root-model-review.json").read_bytes())
        self.native = Native(s, self.root)
        self.lease = dc.claim_launch_lease(self.root / "leases", self.binding["contractSHA256"], self.run_id, AT)
        self.verify = lambda: me.verify_package(self.root, self.binding, self.c, self.config)
        self.snapshots = me.SnapshotReader(self.native, self.c, self.binding, self.root,
                                          self.lease, self.verify, clock=lambda: AT)
        self.provider, self.events = Provider(), []
        self.spool = self.root / "model-spool"
        self.run_dir = self.spool / self.run_id
        self.state_dir = self.root / "delivery-state" / self.run_id

    def runner(self):
        return me.ReportRunner(self.config, self.verify(), self.native.get_budget_or_run,
            self.provider, self.spool, env={"PAPERCLIP_RUN_ID": self.run_id, "PAPERCLIP_AGENT_ID": pp.PRODUCER},
            clock=lambda: AT, emit=self.events.append, stop_paths=[self.root / "STOP"],
            contract=self.c, contract_sha256=self.binding["contractSHA256"], snapshot_reader=self.snapshots)

    def deliver(self):
        return me.deliver_existing(self.run_dir, self.config, self.c, self.binding["contractSHA256"],
                                   self.native, self.snapshots, self.state_dir, clock=lambda: AT)

    def test_complete_composition_reads_actual_zip_and_delivers_only_report(self):
        gate_before = dc.gate_fingerprint(self.native.gate)
        self.runner().run()
        result = self.deliver()
        self.assertEqual(result["outcomes"]["nativeDelivery"], "CONFIRMED")
        self.assertEqual(self.native.task["status"], "done")
        self.assertEqual(dc.gate_fingerprint(self.native.gate), gate_before)
        self.assertEqual(result["providerRequests"], 3)
        self.assertEqual(result["usage"], dict(input_tokens=300, cached_input_tokens=30, output_tokens=120))
        self.assertEqual(result["usageReconciliation"]["observedCacheWriteTokens"], [20, 20, 20])
        self.assertEqual(len([e for e in self.events if e["type"] == "turn.completed"]), 1)
        self.assertEqual(self.provider.posts[-1]["tool_choice"], "none")
        self.assertEqual([x["max_output_tokens"] for x in self.provider.posts], [2048, 2048, 8192])
        self.assertEqual(self.native.document["body"].encode(), (self.run_dir / "report.md").read_bytes())
        self.assertTrue(all(len(br.canonical(x)) <= 24000 for x in self.provider.posts))

    def test_reserve_is_below_fixed_cap(self):
        self.assertEqual(sum(br.TURN_RESERVES), br.decimal.Decimal("0.043644"))
        self.assertEqual(br.PILOT_CAP, br.decimal.Decimal("0.05"))

    def test_guard_rejects_changed_gate_before_first_intent(self):
        self.native.gate["statusVersion"] += 1
        with self.assertRaises(dc.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)
        self.assertFalse(list(self.spool.glob("*/*-dispatch.json")))

    def test_guard_rechecked_before_second_intent(self):
        self.provider.after = lambda n: self.native.gate.update(statusVersion=999) if n == 1 else None
        with self.assertRaises(dc.Rejected): self.runner().run()
        self.assertEqual(len(self.provider.posts), 1)
        self.assertEqual([p.name for p in self.run_dir.glob("*-dispatch.json")], ["01-dispatch.json"])

    def test_input_changed_between_turns_stops_before_next_intent(self):
        runner = self.runner()
        read = runner.broker.tool
        def changed_after_first_read(name, args):
            result = read(name, args)
            (self.root / "inputs.zip").write_bytes(b"changed")
            return result
        runner.broker.tool = changed_after_first_read
        with self.assertRaises(dc.Rejected): runner.run()
        self.assertEqual(len(self.provider.posts), 1)
        self.assertFalse((self.run_dir / "02-dispatch.json").exists())

    def test_missing_root_authorization_before_provider(self):
        self.binding["dispatchAuthorized"] = False
        with self.assertRaises(dc.Rejected): self.runner()
        self.assertFalse(self.provider.posts)

    def test_wrong_review_hash_before_provider(self):
        self.binding["rootReviewSHA256"] = "0" * 64
        with self.assertRaises(dc.Rejected): self.runner()
        self.assertFalse(self.provider.posts)

    def test_probe_mode_has_no_provider_path(self):
        self.c["workMode"] = "delivery_probe"
        with self.assertRaises(dc.Rejected): self.runner()
        self.assertFalse(self.provider.posts)

    def test_doc_already_present_stops_before_cost(self):
        self.native.document = {"body": "other report"}
        with self.assertRaises(dc.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)

    def test_pending_receipts_are_not_spurious_hold(self):
        self.assertEqual(self.runner().preflight(), self.run_id)

    def test_native_effective_unpriced_blocks(self):
        self.native.overview["policies"][1]["unpricedEventCount"] = 1
        with self.assertRaises(br.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)

    def test_native_hardstop_cannot_be_disabled(self):
        self.native.overview["policies"][0]["hardStopEnabled"] = False
        with self.assertRaises(br.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)

    def test_historic_buffer_preserved(self):
        self.native.overview["policies"][1]["remainingAmount"] = 118
        with self.assertRaises(br.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)

    def test_stop_file_prevents_all_provider_posts(self):
        (self.root / "STOP").write_text("offline stop")
        with self.assertRaises(br.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)

    def test_unknown_provider_does_not_retry_or_deliver(self):
        def timeout(response, turn): raise TimeoutError("offline fixture")
        self.provider.mutate = timeout
        with self.assertRaises(br.UnknownBilling): self.runner().run()
        self.assertEqual(len(self.provider.posts), 1)
        self.assertTrue((self.spool / "UNKNOWN.json").exists())
        self.assertFalse(self.native.document)

    def test_incomplete_final_preserves_usage_without_report_or_delivery(self):
        self.provider.mutate = lambda r, n: r.update(status="incomplete") if n == 3 else None
        with self.assertRaises(br.Rejected): self.runner().run()
        self.assertTrue((self.run_dir / "03-usage.json").exists())
        self.assertFalse((self.run_dir / "result.json").exists())
        self.assertEqual(len(self.provider.posts), 3)

    def test_empty_usage_receipt_cannot_be_reconciled(self):
        self.runner().run(); (self.run_dir / "01-usage.json").write_text("{}")
        with self.assertRaises(dc.Rejected): self.deliver()
        self.assertFalse(self.native.document)

    def test_partial_dispatch_receipt_cannot_be_reconciled(self):
        self.runner().run(); (self.run_dir / "01-dispatch.json").write_text("{}")
        with self.assertRaises(dc.Rejected): self.deliver()
        self.assertFalse(self.native.document)

    def test_truncated_usage_receipt_cannot_be_reconciled(self):
        self.runner().run(); (self.run_dir / "01-usage.json").write_text('{"usage":')
        with self.assertRaises(Exception): self.deliver()
        self.assertFalse(self.native.document)

    def test_aggregate_usage_is_verified_not_constant(self):
        self.runner().run()
        value = read_json(self.run_dir / "result.json"); value["usage"]["input_tokens"] += 1
        write(self.run_dir / "result.json", value)
        with self.assertRaises(dc.Rejected): self.deliver()
        self.assertFalse(self.native.document)

    def test_changed_report_cannot_be_delivered(self):
        self.runner().run(); (self.run_dir / "report.md").write_text("different" * 100)
        with self.assertRaises(dc.Rejected): self.deliver()
        self.assertFalse(self.native.document)

    def test_same_active_run_delivery_recovery_does_not_reinfer_or_repeat_put(self):
        self.runner().run(); self.native.patch_error = RuntimeError("fixture HTTP 400")
        with self.assertRaises(RuntimeError): self.deliver()
        self.assertTrue((self.run_dir / "report.md").exists())
        result = self.deliver()
        self.assertEqual(result["outcomes"]["nativeDelivery"], "CONFIRMED")
        self.assertEqual(len(self.provider.posts), 3)
        self.assertEqual(len([c for c in self.native.calls if c[0] == "PUT"]), 1)
        patch_bodies = [c[2] for c in self.native.calls if c[0] == "PATCH"]
        self.assertEqual(len(patch_bodies), 2); self.assertEqual(patch_bodies[0], patch_bodies[1])
        self.assertEqual(len([e for e in self.events if e["type"] == "turn.completed"]), 1)

    def test_uncertain_done_patch_is_reconciled_by_reads_only(self):
        def committed_then_timeout(native):
            native.task["status"] = "done"
            raise TimeoutError("fixture response lost")
        self.runner().run(); self.native.patch_error = committed_then_timeout
        with self.assertRaises(TimeoutError): self.deliver()
        result = self.deliver()
        self.assertEqual(result["deliveryMode"], "READ_ONLY_RECONCILIATION")
        self.assertEqual(len(self.provider.posts), 3)
        self.assertEqual(len([c for c in self.native.calls if c[0] == "PATCH"]), 1)

    def test_foreign_registered_bytes_refuse_delivery(self):
        self.runner().run(); self.native.document = {"body": "another report"}
        with self.assertRaises(dc.Rejected): self.deliver()
        self.assertFalse([c for c in self.native.calls if c[0] == "PATCH"])

    def test_second_native_run_cannot_take_same_contract_lease(self):
        with self.assertRaises(dc.Rejected):
            dc.claim_launch_lease(self.root / "leases", self.binding["contractSHA256"],
                                  "00000000-0000-0000-0000-000000000099", AT)
        self.assertFalse(self.provider.posts)

    def test_terminal_run_cannot_resume_delivery_or_reinfer(self):
        self.runner().run()
        self.native.run["status"] = "failed"
        with self.assertRaises(dc.Rejected): self.deliver()
        self.assertEqual(len(self.provider.posts), 3)
        self.assertFalse([c for c in self.native.calls if c[0] in ("PUT", "PATCH")])

    def test_human_review_policy_cannot_be_reclassified_report_only(self):
        self.native.task["reviewPolicy"] = "human_only"
        with self.assertRaises(dc.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)

    def test_old_issue_cannot_be_reused_even_with_matching_id(self):
        self.native.task["createdAt"] = "2026-12-10T00:00:00+01:00"
        with self.assertRaises(dc.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)

    def test_second_model_execution_cannot_repeat_same_run(self):
        self.runner().run()
        with self.assertRaises(FileExistsError): self.runner().run()
        self.assertEqual(len(self.provider.posts), 3)

    def test_broker_pins_full_pdf_and_two_verbatim_reads(self):
        broker = self.verify()
        self.assertEqual(broker.spec["publicPdfSHA256"], PDF_SHA256)
        self.assertEqual([p["length"] for p in self.config["read_plan"]], [3584, 2010])
        self.assertEqual(len(broker.spec["referencesInPdf"]), 3)
        for plan in self.config["read_plan"]:
            read = broker.tool("read_text", plan)
            self.assertEqual(read["provenance"]["externalSourceContents"], "NOT_FETCHED")
        with self.assertRaises(ValueError): broker.tool("shell", {"command": "echo forbidden"})

    def test_old_39_schema_not_accepted_as_source_review(self):
        spec = read_json(self.root / "input-manifest.json"); spec["schema"] = "cric.preview-review.39.v1"
        write(self.root / "input-manifest.json", spec)
        with self.assertRaises(ValueError): Broker(self.root / "inputs.zip", self.root / "input-manifest.json")

    def test_own_version_precedes_historical_probe_import(self):
        result = subprocess.run([sys.executable, str(HERE / "model_entrypoint.py"), "--version"],
                                capture_output=True, text=True, timeout=10, check=True)
        self.assertEqual(result.stdout.strip(), "cric-model-report-v4/20261211")
        self.assertNotIn("delivery-probe", result.stdout)

    def test_installed_codex_transport_is_recognized_without_interpretation(self):
        observed = ["exec", "--json", "-c", 'sandbox_mode="workspace-write"',
            "-c", "sandbox_workspace_write.network_access=true", "--model", "gpt-6-luna",
            "-c", 'model_reasoning_effort="medium"', "-"]
        prefix = ["-c", "features.shell_snapshot=false", "-c", 'shell_environment_policy.inherit="all"',
            "-c", "shell_environment_policy.ignore_default_excludes=true", "-c",
            'shell_environment_policy.include_only=["PATH","PAPERCLIP_RUN_ID"]']
        self.assertEqual(transport_mode(observed, self.run_id), "model")
        self.assertEqual(transport_mode(prefix + observed, self.run_id), "model")
        self.assertEqual(transport_mode(prefix + ["--profile", "paperclip-observability-" + self.run_id] + observed,
                                        self.run_id), "model")
        self.assertFalse(self.provider.posts)

    def test_cli_cannot_select_prompt_model_profile_or_resume(self):
        base = ["exec", "--json", "-c", 'sandbox_mode="workspace-write"',
                "-c", "sandbox_workspace_write.network_access=true", "--model", "gpt-6-luna",
                "-c", 'model_reasoning_effort="medium"', "-"]
        for args in [base[:-1] + ["user prompt"], base[:-1] + ["resume", self.run_id, "-"],
                     [x if x != "gpt-6-luna" else "another-model" for x in base],
                     ["--profile", "arbitrary/path"] + base,
                     [x if x != "sandbox_workspace_write.network_access=true" else
                      "sandbox_workspace_write.network_access=false" for x in base]]:
            with self.subTest(argsKind=args[0]), self.assertRaises(ValueError):
                transport_mode(args, self.run_id)
        self.assertFalse(self.provider.posts)


read_json = me.read_json

if __name__ == "__main__":
    unittest.main(verbosity=2)
