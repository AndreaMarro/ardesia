import copy
import datetime as dt
import fcntl
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import live_runner as lr

COMPANY = "f481b77b-34ab-40a9-8e1d-5d7456b74dbd"
PROJECT = "090d98eb-333b-4bba-8c95-236e8fd27dae"
AGENT = "4e50d6a2-8400-4864-b675-69428bfbf0fa"
ISSUE = "c94bfa64-0e44-4b1e-9733-fc470f6594d6"
RUN = "7b08bba0-6c8a-4f4d-8b5a-4024061934d0"
DIGEST = "a" * 64


def config():
    return {"schema": "cric.readonly-pilot.v1", "pilot_id": "test-local-only", "company_id": COMPANY, "project_id": PROJECT, "agent_id": AGENT, "issue_id": ISSUE, "task": "links", "archive": "/tmp/preview.zip", "manifest": "/tmp/manifest.json", "archive_sha256": DIGEST, "manifest_sha256": "b" * 64, "expires_at": "2026-12-11T23:59:59+01:00"}


def overview():
    return {"companyId": COMPANY, "activeIncidents": [], "policies": [dict(scopeType=scope, scopeId=ident, isActive=True, metric="billed_cents", status="ok", hardStopEnabled=True, unpricedUsagePolicy="block", unpricedEventCount=0, pendingRunCount=2, paused=False, remainingAmount=balance) for scope, ident, balance in (("company", COMPANY, 844.23856), ("project", PROJECT, 644.23856), ("agent", AGENT, 25))]}


class FakeNative:
    def __init__(self):
        self.budgets = overview()
        self.run = {"id": RUN, "status": "running", "companyId": COMPANY, "agentId": AGENT, "issueId": ISSUE, "contextSnapshot": {"projectId": PROJECT}}
        self.calls = []

    def __call__(self, path):
        self.calls.append(path)
        return copy.deepcopy(self.budgets if path.endswith("/budgets/overview") else self.run)


class FakeBroker:
    base_sha = "b" * 40
    archive_digest = DIGEST

    def __init__(self):
        self.calls = []

    def tool(self, name, args):
        self.calls.append((name, args))
        if name == "read_text":
            lr.require(args["name"] == "index.html", "not an approved artifact")
            return {"name": "index.html", "sha256": DIGEST, "offset": args["offset"], "totalCharacters": 70, "text": "<h1>Fisica per Medicina</h1><a href='estratto.pdf'>Apri anteprima</a>"}
        if name == "list_artifacts":
            lr.require(args == {}, "unexpected arguments")
            return {"files": {"index.html": DIGEST}}
        if name == "run_check":
            lr.require(args == {"check": "preview-integrity"}, "unknown check")
            return {"check": "preview-integrity", "result": {"pass": True}, "evidenceSha256": DIGEST}
        raise lr.Rejected("not permitted")


def function(name="read_text", args=None):
    return {"type": "function_call", "id": "fc_test", "call_id": "call_test", "name": name, "arguments": json.dumps(args or {"name": "index.html", "offset": 0, "length": 1000})}


def response(output, ident="resp_test"):
    return {"id": ident, "model": lr.MODEL, "service_tier": "default", "status": "completed", "usage": {"input_tokens": 200, "input_tokens_details": {"cached_tokens": 20}, "output_tokens": 50}, "output": output}


def message(text=None):
    return {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": text or ("Ho letto index.html, SHA256 " + DIGEST + ". Il titolo è leggibile; il collegamento all’anteprima è presente. Verifica HTTPS e file PDF non eseguita.")}]}


class FakeProvider:
    def __init__(self, outputs=None):
        self.outputs = outputs if outputs is not None else [response([function()], "resp_first"), response([message()], "resp_final")]
        self.posts = []
        self.models = [{"id": lr.MODEL}]

    def __call__(self, method, path, body):
        if method == "GET":
            return {"data": self.models}, {"requestId": "req_models", "httpStatus": 200}
        self.posts.append(body)
        if not self.outputs:
            raise AssertionError("more calls than scripted")
        value = self.outputs.pop(0)
        if isinstance(value, Exception):
            raise value
        return copy.deepcopy(value), {"requestId": "req_" + str(len(self.posts)), "httpStatus": 200}


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)
        self.native = FakeNative()
        self.provider = FakeProvider()
        self.broker = FakeBroker()
        self.events = []
        self.env = {"PAPERCLIP_RUN_ID": RUN, "PAPERCLIP_AGENT_ID": AGENT}

    def runner(self, **kw):
        options = dict(config=config(), broker=self.broker, native_get=self.native, provider=self.provider, spool=self.path / "spool", env=self.env, clock=lambda: dt.datetime(2026, 12, 11, 0, 0, tzinfo=dt.timezone.utc), emit=self.events.append)
        options.update(kw)
        return lr.Runner(**options)

    def test_positive_tool_read_then_report_and_exact_usage(self):
        result = self.runner().run()
        obj = json.loads(result.read_text())
        self.assertEqual(len(self.provider.posts), 2)
        self.assertEqual(len(self.broker.calls), 1)
        self.assertEqual(obj["usage"], {"input_tokens": 400, "cached_input_tokens": 40, "output_tokens": 100})
        self.assertEqual(obj["status"], "MODEL_REPORT_READY_REVIEW_REQUIRED")
        self.assertEqual(obj["humanApproval"], "NOT_RUN")
        self.assertEqual(self.events[-1], {"type": "turn.completed", "usage": obj["usage"]})
        self.assertTrue((result.parent / "01-dispatch.json").exists())
        self.assertTrue((result.parent / "01-provider.json").exists())
        self.assertTrue((result.parent / "01-tool.json").exists())
        self.assertGreaterEqual(sum(p.endswith("budgets/overview") for p in self.native.calls), 3)

    def test_pending_receipts_do_not_create_false_hold(self):
        self.assertEqual(self.runner().preflight(), RUN)

    def test_native_unpriced_block_stops_before_post(self):
        self.native.budgets["policies"][1]["unpricedEventCount"] = 1
        with self.assertRaises(lr.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)

    def test_disabled_hard_stop_rejected(self):
        self.native.budgets["policies"][0]["hardStopEnabled"] = False
        with self.assertRaises(lr.Rejected): self.runner().run()

    def test_unknown_policy_cannot_be_ignored(self):
        self.native.budgets["policies"][2]["unpricedUsagePolicy"] = "allow"
        with self.assertRaises(lr.Rejected): self.runner().run()

    def test_historic_buffer_preserved(self):
        self.native.budgets["policies"][1]["remainingAmount"] = 118.2
        with self.assertRaises(lr.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)

    def test_identity_mismatch(self):
        self.env["PAPERCLIP_AGENT_ID"] = COMPANY
        with self.assertRaises(lr.Rejected): self.runner().run()

    def test_run_must_be_actually_running(self):
        self.native.run["status"] = "queued"
        with self.assertRaises(lr.Rejected): self.runner().run()

    def test_project_mismatch_rejected(self):
        self.native.run["contextSnapshot"]["projectId"] = COMPANY
        with self.assertRaises(lr.Rejected): self.runner().run()

    def test_expired_config_rejected(self):
        future = lambda: dt.datetime(2026, 12, 12, tzinfo=dt.timezone.utc)
        with self.assertRaises(lr.Rejected): self.runner(clock=future).run()

    def test_stop_file_prevents_dispatch(self):
        p = self.path / "STOP"
        p.touch()
        with self.assertRaises(lr.Rejected): self.runner(stop_paths=[p]).run()

    def test_exact_model_availability_required(self):
        self.provider.models = [{"id": "gpt-6-luna-new-alias"}]
        with self.assertRaises(lr.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)

    def test_unknown_timeout_is_not_retried_and_leaves_hold(self):
        self.provider.outputs = [TimeoutError("socket timed out")]
        with self.assertRaises(lr.UnknownBilling): self.runner().run()
        self.assertEqual(len(self.provider.posts), 1)
        self.assertTrue((self.path / "spool" / "UNKNOWN.json").exists())
        self.assertFalse(any(e["type"] == "turn.completed" for e in self.events))
        with self.assertRaises(lr.Rejected): self.runner().run()
        self.assertEqual(len(self.provider.posts), 1)

    def test_wrong_returned_model_is_uncertain_not_repriced(self):
        self.provider.outputs[0]["model"] = "expensive-model"
        with self.assertRaises(lr.UnknownBilling): self.runner().run()
        self.assertEqual(len(self.provider.posts), 1)

    def test_wrong_tier_rejected(self):
        self.provider.outputs[0]["service_tier"] = "priority"
        with self.assertRaises(lr.UnknownBilling): self.runner().run()

    def test_missing_usage_is_unknown_not_zero(self):
        del self.provider.outputs[0]["usage"]
        with self.assertRaises(lr.UnknownBilling): self.runner().run()
        self.assertFalse(any(e["type"] == "turn.completed" for e in self.events))

    def test_duplicate_run_cannot_invoke_provider_again(self):
        self.runner().run()
        with self.assertRaises((FileExistsError, lr.Rejected)): self.runner().run()
        self.assertEqual(len(self.provider.posts), 2)

    def test_pilot_cannot_be_reused_under_new_run_id(self):
        self.runner().run()
        new_run = "12345678-1234-4234-8234-123456789abc"
        self.env["PAPERCLIP_RUN_ID"] = new_run
        self.native.run["id"] = new_run
        with self.assertRaises(FileExistsError): self.runner().run()
        self.assertEqual(len(self.provider.posts), 2)

    def test_global_lock_excludes_concurrent_pilot(self):
        p = self.path / "spool"
        p.mkdir()
        with (p / "pilot.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaises(lr.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)

    def test_interruption_after_dispatch_still_holds_future_pilot(self):
        old = self.path / "spool" / "old-run"
        old.mkdir(parents=True)
        lr.immutable(old / "01-dispatch.json", {"state": "dispatch_committed"})
        with self.assertRaises(lr.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)

    def test_partial_or_empty_usage_receipt_does_not_clear_hold(self):
        old = self.path / "spool" / "old-run"
        old.mkdir(parents=True)
        lr.immutable(old / "01-dispatch.json", {"state": "dispatch_committed"})
        for raw in ('{}', '{"usage":', ''):
            with self.subTest(raw=raw):
                (old / "01-usage.json").write_text(raw)
                with self.assertRaises(lr.Rejected): self.runner().run()
                self.assertFalse(self.provider.posts)

    def test_usage_receipt_must_match_saved_provider_response(self):
        old = self.path / "spool" / "old-run"
        old.mkdir(parents=True)
        lr.immutable(old / "01-dispatch.json", {"state": "dispatch_committed"})
        lr.immutable(old / "01-provider.json", {"response": response([message()], "resp_original")})
        lr.immutable(old / "01-usage.json", {"billingState": "usage_received", "providerResponseId": "resp_different", "usage": {"input_tokens": 200, "cached_input_tokens": 20, "output_tokens": 50}})
        with self.assertRaises(lr.Rejected): self.runner().run()
        self.assertFalse(self.provider.posts)

    def test_no_tool_false_success_rejected(self):
        self.provider.outputs = [response([message()])]
        with self.assertRaises(lr.Rejected): self.runner().run()
        self.assertFalse((self.path / "spool" / RUN / "result.json").exists())
        self.assertEqual(self.events[-1]["usage"]["input_tokens"], 200)

    def test_final_without_observed_hash_rejected(self):
        self.provider.outputs[1] = response([message("Ho verificato index.html e tutto sembra corretto. Questo testo non contiene il riferimento verificabile all’artefatto letto.")])
        with self.assertRaises(lr.Rejected): self.runner().run()

    def test_shell_tool_never_executed(self):
        self.provider.outputs = [response([function("shell", {"command": "touch forbidden"})])]
        with self.assertRaises(lr.Rejected): self.runner().run()
        self.assertFalse(self.broker.calls)

    def test_path_escape_rejected_by_broker(self):
        self.provider.outputs = [response([function(args={"name": "../../secrets", "offset": 0, "length": 100})])]
        with self.assertRaises(lr.Rejected): self.runner().run()

    def test_read_slice_bound(self):
        self.provider.outputs = [response([function(args={"name": "index.html", "offset": 0, "length": 5001})])]
        with self.assertRaises(lr.Rejected): self.runner().run()
        self.assertFalse(self.broker.calls)

    def test_parallel_tools_rejected(self):
        self.provider.outputs = [response([function(), function()])]
        with self.assertRaises(lr.Rejected): self.runner().run()
        self.assertFalse(self.broker.calls)

    def test_three_turns_are_absolute_limit(self):
        self.provider.outputs = [response([function()], "resp_1"), response([function()], "resp_2"), response([function()], "resp_3")]
        with self.assertRaises(lr.Rejected): self.runner().run()
        self.assertEqual(len(self.provider.posts), 3)
        self.assertEqual(len(self.broker.calls), 2)

    def test_last_turn_forces_final_report_without_tools(self):
        self.provider.outputs = [response([function()], "resp_1"), response([function()], "resp_2"), response([message()], "resp_3")]
        self.runner().run()
        self.assertEqual(len(self.provider.posts), 3)
        self.assertEqual(self.provider.posts[-1]["tool_choice"], "none")
        self.assertIn("ultima richiesta", self.provider.posts[-1]["instructions"])

    def test_payload_byte_limit(self):
        with self.assertRaises(lr.Rejected): self.runner().payload([{"role": "user", "content": "a" * 24000}], 1)

    def test_request_disables_hosted_tools_and_storage(self):
        self.runner().run()
        for body in self.provider.posts:
            self.assertFalse(body["store"])
            self.assertFalse(body["parallel_tool_calls"])
            self.assertEqual(body["max_output_tokens"], 8192)
            self.assertEqual(body["service_tier"], "default")
            self.assertTrue(all(t["type"] == "function" for t in body["tools"]))
            self.assertLessEqual(len(lr.canonical(body)), 24000)

    def test_immutable_receipts_do_not_overwrite(self):
        path = self.path / "receipt.json"
        lr.immutable(path, {"value": 1})
        with self.assertRaises(FileExistsError): lr.immutable(path, {"value": 2})
        self.assertEqual(json.loads(path.read_text())["value"], 1)

    def test_duplicate_json_keys_and_nan_rejected(self):
        for raw in ('{"x":1,"x":2}', '{"x":NaN}'):
            with self.assertRaises(lr.Rejected): lr.parse_json(raw)

    def test_provider_redirect_is_not_followed(self):
        connection = mock.Mock()
        response_mock = mock.Mock(status=302)
        response_mock.read.return_value = b"redirect"
        connection.getresponse.return_value = response_mock
        with mock.patch.object(lr.http.client, "HTTPSConnection", return_value=connection) as constructor:
            with self.assertRaises(lr.Rejected): lr.FixedHttp("dummy-local-test-key").provider("POST", "/v1/responses", {})
        self.assertEqual(constructor.call_count, 1)
        self.assertEqual(constructor.call_args.args, ("api.openai.com", 443))
        self.assertEqual(connection.request.call_count, 1)

    def test_provider_rejects_nonallowlisted_path(self):
        with self.assertRaises(lr.Rejected): lr.FixedHttp("dummy").provider("POST", "https://elsewhere.test/", {})

    def test_native_reads_use_only_managed_agent_credentials(self):
        connection = mock.Mock()
        response_mock = mock.Mock(status=200)
        response_mock.read.return_value = b'{"status":"running"}'
        connection.getresponse.return_value = response_mock
        transport = lr.FixedHttp("provider-test-key", "native-test-key", RUN)
        with mock.patch.object(lr.http.client, "HTTPConnection", return_value=connection) as constructor:
            result = transport.native_get("/api/heartbeat-runs/" + RUN)
        self.assertEqual(result, {"status": "running"})
        self.assertEqual(constructor.call_args.args, ("127.0.0.1", 3100))
        self.assertEqual(connection.request.call_args.args, ("GET", "/api/heartbeat-runs/" + RUN))
        headers = connection.request.call_args.kwargs["headers"]
        self.assertEqual(headers["Authorization"], "Bearer native-test-key")
        self.assertEqual(headers["X-Paperclip-Run-Id"], RUN)
        self.assertEqual(headers["Origin"], "http://127.0.0.1:3100")
        self.assertNotIn("provider-test-key", str(headers))

    def test_native_http_error_identifies_route_without_leaking_body(self):
        connection = mock.Mock()
        response_mock = mock.Mock(status=403)
        response_mock.read.return_value = b'{"error":"sensitive body native-test-key"}'
        connection.getresponse.return_value = response_mock
        transport = lr.FixedHttp("provider-test-key", "native-test-key", RUN)
        path = "/api/companies/" + COMPANY + "/budgets/overview"
        with mock.patch.object(lr.http.client, "HTTPConnection", return_value=connection):
            with self.assertRaises(lr.Rejected) as error:
                transport.native_get(path)
        self.assertEqual(str(error.exception), "native GET " + path + " returned HTTP 403")
        response_mock.read.assert_not_called()
        connection.close.assert_called_once()

    def test_native_key_absence_never_falls_back_to_implicit_board(self):
        with mock.patch.object(lr.http.client, "HTTPConnection") as constructor:
            with self.assertRaisesRegex(lr.Rejected, "managed Paperclip key"):
                lr.FixedHttp("provider-test-key", None, RUN).native_get("/api/heartbeat-runs/" + RUN)
        constructor.assert_not_called()

    def test_native_rejects_arbitrary_paths_and_header_injection(self):
        with mock.patch.object(lr.http.client, "HTTPConnection") as constructor:
            for path in ("https://elsewhere.test/", "/api/agents", "/api/heartbeat-runs/" + RUN + "?secret=value", "/api/companies/../budgets/overview"):
                with self.assertRaises(lr.Rejected):
                    lr.FixedHttp("provider-test-key", "native-test-key", RUN).native_get(path)
            with self.assertRaises(lr.Rejected):
                lr.FixedHttp("provider-test-key", "native-test-key\nother: value", RUN).native_get("/api/heartbeat-runs/" + RUN)
        constructor.assert_not_called()

    def test_provider_never_receives_native_credential_or_run_header(self):
        connection = mock.Mock()
        response_mock = mock.Mock(status=200)
        response_mock.read.return_value = b'{"data":[]}'
        response_mock.getheader.return_value = "request-test"
        connection.getresponse.return_value = response_mock
        with mock.patch.object(lr.http.client, "HTTPSConnection", return_value=connection):
            lr.FixedHttp("provider-test-key", "native-test-key", RUN).provider("GET", "/v1/models")
        headers = connection.request.call_args.kwargs["headers"]
        self.assertEqual(headers["Authorization"], "Bearer provider-test-key")
        self.assertNotIn("X-Paperclip-Run-Id", headers)
        self.assertNotIn("native-test-key", str(headers))

    def test_provider_tls_uses_installed_ca_bundle_with_verification(self):
        import certifi
        with mock.patch.object(lr.ssl, "create_default_context", wraps=lr.ssl.create_default_context) as create:
            context = lr.provider_tls_context()
        create.assert_called_once_with(cafile=certifi.where())
        self.assertEqual(context.verify_mode, lr.ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)
        self.assertGreater(len(context.get_ca_certs()), 0)

    def test_provider_tls_rejects_disabled_verification(self):
        for mode, hostname in ((lr.ssl.CERT_NONE, True), (lr.ssl.CERT_REQUIRED, False)):
            with mock.patch.object(lr.ssl, "create_default_context", return_value=mock.Mock(verify_mode=mode, check_hostname=hostname)):
                with self.assertRaisesRegex(lr.Rejected, "TLS verification required"):
                    lr.provider_tls_context()

    def test_expanded_output_remains_within_existing_pilot_cap(self):
        self.assertEqual(lr.MAX_OUTPUT, 8192)
        self.assertEqual(lr.MAX_TURNS * lr.TURN_RESERVE, lr.decimal.Decimal("0.049788"))
        self.assertLessEqual(lr.MAX_TURNS * lr.TURN_RESERVE, lr.PILOT_CAP)
        self.assertEqual(lr.PILOT_CAP, lr.decimal.Decimal("0.05"))

    def test_truncated_provider_answer_keeps_usage_and_fails_without_retry(self):
        incomplete = response([message()], "resp_truncated")
        incomplete.update(status="incomplete", incomplete_details={"reason": "max_output_tokens"})
        self.provider.outputs = [response([function()], "resp_read"), incomplete]
        with self.assertRaisesRegex(lr.Rejected, "response incomplete"):
            self.runner().run()
        self.assertEqual(len(self.provider.posts), 2)
        self.assertFalse((self.path / "spool" / RUN / "report.md").exists())
        self.assertTrue((self.path / "spool" / RUN / "02-usage.json").exists())
        self.assertEqual(self.events[-1]["type"], "turn.completed")


if __name__ == "__main__":
    unittest.main()
