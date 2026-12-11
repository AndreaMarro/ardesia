#!/Library/Frameworks/Python.framework/Versions/3.13/bin/python3
"""Single bounded model report plus v4 delivery. No scheduler or automatic retry."""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys

from transport_argv import transport_mode

# The historical probe has an import-time --version/--help handler. Resolve our
# own transport before importing it, without changing its verified bytes.
if __name__ == "__main__":
    try:
        _transport = transport_mode(sys.argv[1:], os.environ.get("PAPERCLIP_RUN_ID"))
    except ValueError:
        print('{"type":"turn.failed","error":{"message":"Unsupported bounded adapter transport; no provider was called"}}', flush=True)
        raise SystemExit(2)
    if _transport == "version":
        print("cric-model-report-v4/20261211")
        raise SystemExit(0)

import bounded_runner as br
import delivery_contract as dc
from input_broker import Broker
from native_delivery_probe import NativeOnly
import pilot_profile

HERE = Path(__file__).resolve().parent
CODE_FILES = ("model_entrypoint.py", "bounded_runner.py", "delivery_contract.py",
              "native_delivery_probe.py", "pilot_profile.py", "input_broker.py",
              "root-review-targets.json", "transport_argv.py")


def read_json(path):
    return br.parse_json(Path(path).read_bytes())


def verify_package(root, binding, contract, config):
    """A coordinator prepares this binding after review; this function writes nothing."""
    root = Path(root).resolve()
    dc.require(set(binding) == {"schema", "contractSHA256", "configSHA256", "codeSHA256",
                               "dispatchAuthorized", "rootReviewSHA256"}, "invalid binding fields")
    dc.require(binding["schema"] == "cric.model-report-binding.v4"
               and binding["dispatchAuthorized"] is True, "model dispatch is not authorized")
    dc.require(contract.get("workMode") == "model_report"
               and contract.get("producerAgentId") == pilot_profile.PRODUCER,
               "only the fixed Luna model-report producer is supported")
    dc.require(dc.digest(contract) == binding["contractSHA256"]
               and dc.digest(config) == binding["configSHA256"], "contract/config changed")
    review_raw = (root / "root-model-review.json").read_bytes()
    review = br.parse_json(review_raw)
    dc.require(br.sha(review_raw) == binding["rootReviewSHA256"]
               and review.get("decision") == "APPROVED_FOR_SINGLE_MODEL_REPORT"
               and review.get("contractSHA256") == binding["contractSHA256"]
               and review.get("configSHA256") == binding["configSHA256"]
               and review.get("codeSHA256") == binding["codeSHA256"]
               and review.get("inputManifestSHA256") == contract["inputManifestSHA256"]
               and review.get("maxProviderUsd") == "0.05" and bool(review.get("recordedAt")),
               "root review does not authorize this exact bounded binding")
    dc.require(set(binding["codeSHA256"]) == set(CODE_FILES), "incomplete executable pins")
    for name in CODE_FILES:
        dc.require(br.sha((root / name).read_bytes()) == binding["codeSHA256"][name],
                   "reviewed code or root targets changed: " + name)
    dc.require(contract["entrypointSHA256"] == binding["codeSHA256"]["model_entrypoint.py"],
               "contract points to another executable")
    dc.require(config["task"] == pilot_profile.ROLE and
               all(config[a] == contract[b] for a, b in (
                   ("company_id", "companyId"), ("project_id", "projectId"),
                   ("agent_id", "producerAgentId"), ("issue_id", "reportIssueId"))),
               "config and report contract identities differ")
    dc.require(dc.timestamp(config["expires_at"]) == dc.timestamp(contract["expiresAt"]),
               "runner and delivery expiry differ")
    for key, name in (("archive", "inputs.zip"), ("manifest", "input-manifest.json")):
        dc.require(Path(config[key]).resolve() == root / name, "input is outside this package")
        dc.require(br.sha((root / name).read_bytes()) == config[key + "_sha256"],
                   "fixed input changed")
    dc.require(config["manifest_sha256"] == contract["inputManifestSHA256"],
               "contract input manifest differs")
    broker = Broker(config["archive"], config["manifest"])
    dc.require(broker.spec["readPlans"][pilot_profile.ROLE] == config["read_plan"],
               "read plan differs from the pinned input manifest")
    dc.require(sum(br.TURN_RESERVES) <= br.decimal.Decimal("0.05"), "C2 cap exceeded")
    return broker


class SnapshotReader:
    """Same bounded native reads as the successful probe, with package pin checks."""
    def __init__(self, client, contract, binding, root, lease, verify, clock=br.now):
        self.client, self.contract, self.binding = client, contract, binding
        self.root, self.lease, self.verify, self.clock = Path(root), lease, verify, clock

    def __call__(self):
        self.verify()
        observed = self.clock().isoformat()
        c, request = self.contract, self.client.request
        run_id = self.lease["runId"]
        _, run = request("GET", "/api/heartbeat-runs/" + run_id)
        _, task = request("GET", "/api/issues/" + c["reportIssueId"])
        _, gate = request("GET", "/api/issues/" + c["finalGateIssueId"])
        _, agent = request("GET", "/api/agents/" + c["producerAgentId"])
        cfg = agent.get("adapterConfig") or {}
        dc.require(agent.get("adapterType") == "codex_local"
                   and cfg.get("command") == str(self.root / "model_entrypoint.py")
                   and cfg.get("cwd") == str(self.root) and cfg.get("model") == br.MODEL,
                   "native adapter binding changed")
        hb = agent["runtimeConfig"]["heartbeat"]
        path = "/api/issues/" + c["reportIssueId"] + "/documents/report"
        status, _ = request("GET", path, acceptable=(200, 404))
        return {"observedAt": observed, "run": run, "reportIssue": task, "finalGate": gate,
                "launcher": {"kind": "cric-report-delivery-v4", "issueId": c["reportIssueId"],
                    "agentId": agent["id"], "contractSHA256": self.binding["contractSHA256"],
                    "entrypointSHA256": br.sha((self.root / "model_entrypoint.py").read_bytes()),
                    "timerEnabled": hb["enabled"], "wakeOnDemand": hb["wakeOnDemand"],
                    "maxConcurrentRuns": hb["maxConcurrentRuns"], "lease": self.lease},
                "reportDocumentState": {"path": path, "status": status,
                                        "observedAt": self.clock().isoformat()}}


class ReportRunner(br.Runner):
    def __init__(self, *args, contract, contract_sha256, snapshot_reader, **kwargs):
        dc.require(contract.get("workMode") == "model_report", "a probe cannot run a provider")
        self.contract, self.contract_sha256 = contract, contract_sha256
        self.snapshot_reader, self.admission = snapshot_reader, None
        super().__init__(*args, **kwargs)

    def preflight(self):
        run_id = super().preflight()  # native budgets, receipts, expiry, STOP, identity
        snapshot = self.snapshot_reader()
        self.admission = dc.preflight(self.contract, self.contract_sha256, snapshot, self.clock())
        dc.assert_document_absent(self.contract, snapshot, self.clock())
        return run_id  # Called before every durable POST intent in the retained runner.


def reconcile_usage(run_dir, config, contract):
    """Derive readiness from complete immutable receipts; not a billing assertion."""
    run_dir = Path(run_dir)
    result = read_json(run_dir / "result.json")
    report = (run_dir / "report.md").read_bytes()
    dc.require(not (run_dir.parent / "UNKNOWN.json").exists()
               and not list(run_dir.glob("*-unknown.json")), "provider outcome remains unknown")
    dc.require(read_json(run_dir / "config.json") == config, "saved config differs")
    dc.require(result.get("status") == "MODEL_REPORT_READY_REVIEW_REQUIRED"
               and result.get("model") == br.MODEL and result.get("role") == pilot_profile.ROLE
               and result.get("runId") == run_dir.name
               and result.get("issueId") == contract["reportIssueId"]
               and result.get("archiveSha256") == config["archive_sha256"]
               and result.get("requestCount") == br.MAX_TURNS,
               "model result is not complete for this run")
    dc.require(result.get("reportMarkdown", "").encode() == report and len(report.strip()) >= 300,
               "durable report bytes differ")
    input_manifest = read_json(config["manifest"])
    dc.require(result.get("sourceSha") == input_manifest["sourceCommit"], "source commit receipt differs")
    expected = {f"{n:02d}-dispatch.json" for n in range(1, br.MAX_TURNS + 1)}
    dc.require({p.name for p in run_dir.glob("*-dispatch.json")} == expected,
               "dispatch census differs from bounded result")
    total = dict(input_tokens=0, cached_input_tokens=0, output_tokens=0)
    ids, receipts, reads = [], [], []
    cache_writes = []
    for n in range(1, br.MAX_TURNS + 1):
        prefix = f"{n:02d}-"
        response = read_json(run_dir / (prefix + "provider.json"))["response"]
        usage_record = read_json(run_dir / (prefix + "usage.json"))
        request = read_json(run_dir / (prefix + "request.json"))
        dispatch = read_json(run_dir / (prefix + "dispatch.json"))
        dc.require(dispatch.get("state") == "dispatch_committed" and dispatch.get("attempt") == 1
                   and request.get("state") == "prepared_before_dispatch"
                   and request.get("requestUpperUsd") == str(br.TURN_RESERVES[n - 1]),
                   "dispatch or reservation receipt is incomplete")
        dc.require(response.get("status") == "completed" and response.get("model") == br.MODEL
                   and response.get("service_tier") == "default"
                   and isinstance(response.get("id"), str) and response["id"].startswith("resp_"),
                   "incomplete or mismatched provider receipt")
        usage = br.extract_usage(response)
        dc.require(usage["output_tokens"] <= br.OUTPUT_LIMITS[n - 1]
                   and usage_record.get("billingState") == "usage_received"
                   and usage_record.get("providerResponseId") == response["id"]
                   and usage_record.get("usage") == usage, "usage receipt is incomplete or inconsistent")
        body = request["body"]
        dc.require(request.get("payloadSha256") == br.sha(br.canonical(body))
                   and len(br.canonical(body)) <= br.MAX_INPUT_BYTES
                   and body.get("model") == br.MODEL
                   and body.get("max_output_tokens") == br.OUTPUT_LIMITS[n - 1],
                   "request reserve or payload differs")
        ids.append(response["id"])
        for key in total:
            total[key] += usage[key]
        cache_write = (response["usage"].get("input_tokens_details") or {}).get("cache_write_tokens")
        dc.require(cache_write is None or (type(cache_write) is int and 0 <= cache_write <= usage["input_tokens"]),
                   "invalid observed cache-write count")
        cache_writes.append(cache_write)
        names = [prefix + x for x in ("dispatch.json", "request.json", "provider.json", "usage.json")]
        receipts.extend({"file": name, "sha256": br.sha((run_dir / name).read_bytes())} for name in names)
        if n < br.MAX_TURNS:
            tool = read_json(run_dir / (prefix + "tool.json"))
            plan = config["read_plan"][n - 1]
            dc.require(tool.get("providerResponseId") == response["id"]
                       and tool.get("name") == "read_text" and tool.get("arguments") == plan
                       and tool.get("resultSha256") == br.sha(br.canonical(tool["result"]))
                       and len(tool["result"].get("text", "")) == plan["length"]
                       and tool["result"].get("sha256") == input_manifest["files"][plan["name"]]
                       and br.sha(tool["result"]["text"].encode()) == input_manifest["files"][plan["name"]],
                       "mandatory read receipt differs")
            reads.append({"name": plan["name"], "sha256": tool["result"]["sha256"],
                          "offset": plan["offset"], "characters": plan["length"],
                          "provenance": tool["result"].get("provenance")})
    dc.require(len(set(ids)) == len(ids) and total == result.get("usage")
               and reads == result.get("readEvidence"), "aggregate usage or reads differ")
    return report, {"modelState": "completed", "usageReconciled": True,
        "runId": run_dir.name, "issueId": contract["reportIssueId"],
        "inputManifestSHA256": contract["inputManifestSHA256"], "reportSHA256": br.sha(report),
        "providerRequests": len(ids), "providerResponseIds": ids, "usage": total,
        "usageReconciliation": {"scope": "COMPLETE_PROVIDER_USAGE_RECEIPTS_ONLY",
            "receiptSHA256": receipts, "observedCacheWriteTokens": cache_writes,
            "nativePricing": "OBSERVE_SEPARATELY_AFTER_NATIVE_RUN", "providerInvoice": "NOT_OBSERVED"}}


def verify_registered_document(document, report, contract):
    dc.require(document.get("issueId") == contract["reportIssueId"]
               and document.get("companyId") == contract["companyId"]
               and document.get("key") == "report" and document.get("format") == "markdown"
               and dc.valid_uuid(document.get("id")) and dc.valid_uuid(document.get("latestRevisionId"))
               and "lockedAt" in document and document["lockedAt"] is None
               and document.get("body", "").encode() == report, "registered report is not exact and unlocked")


def deliver_existing(run_dir, config, contract, contract_sha256, client, snapshot_reader,
                     state_dir, clock=br.now):
    """No provider callback. Explicit attempt within the SAME still-active native run.

    A terminal run cannot PATCH via this function. A new heartbeat cannot reuse
    the launch lease. Post-exit recovery belongs to the board coordinator and
    never justifies repeating model work. Already-done reconciliation is read-only.
    """
    state_dir = Path(state_dir); state_dir.mkdir(parents=True, exist_ok=True)
    report, artifact = reconcile_usage(run_dir, config, contract)
    snapshot = snapshot_reader()
    path = "/api/issues/" + contract["reportIssueId"] + "/documents/report"
    status, document = client.request("GET", path, acceptable=(200, 404))
    saved_plan_path = state_dir / "delivery-plan.json"
    if snapshot["reportIssue"].get("status") == "done":
        # Read-only reconciliation after an uncertain PATCH; no status fiction.
        dc.require(status == 200 and saved_plan_path.is_file(), "no prior delivery to reconcile")
        verify_registered_document(document, report, contract)
        prior = read_json(saved_plan_path)
        dc.require(prior.get("runId") == artifact["runId"]
                   and prior.get("reportSHA256") == artifact["reportSHA256"]
                   and prior.get("path") == "/api/issues/" + contract["reportIssueId"]
                   and prior.get("documentRevisionId") == document["latestRevisionId"]
                   and prior.get("finalGateId") == contract["finalGateIssueId"]
                   and prior.get("finalGateFingerprint") == contract["finalGateFingerprint"],
                   "prior delivery plan identity differs")
        outcome = dc.confirm_delivery(prior, snapshot["reportIssue"], snapshot["finalGate"])
        return {**artifact, "outcomes": outcome, "deliveryMode": "READ_ONLY_RECONCILIATION"}
    admission = dc.preflight(contract, contract_sha256, snapshot, clock())
    dc.require(admission.run_id == artifact["runId"], "cannot deliver another run's artifact")
    if status == 404:
        dc.require(not (state_dir / "registration-intent.json").exists(),
                   "uncertain prior registration: coordinator must reconcile before retry")
        registration = dc.plan_report_registration(contract, admission, snapshot, report, clock())
        br.immutable(state_dir / "registration-intent.json", registration)
        client.request(registration["method"], registration["path"], registration["body"], acceptable=(200, 201))
        _, document = client.request("GET", path)
    verify_registered_document(document, report, contract)
    artifact["document"] = document
    fresh = snapshot_reader()
    plan = dc.plan_delivery(contract, admission, fresh, artifact, report, clock())
    if saved_plan_path.exists():
        prior = read_json(saved_plan_path)
        dc.require({k: v for k, v in prior.items() if k != "body"} ==
                   {k: v for k, v in plan.items() if k != "body"}
                   and prior["body"].get("status") == "done"
                   and prior["body"].get("commentClientRequestId") == plan["body"]["commentClientRequestId"],
                   "prior delivery plan differs")
        plan = prior  # Identical correlation and original comment, not a blind new operation.
    else:
        br.immutable(saved_plan_path, plan)
    _, updated = client.request(plan["method"], plan["path"], plan["body"])
    _, gate = client.request("GET", "/api/issues/" + contract["finalGateIssueId"])
    return {**artifact, "outcomes": dc.confirm_delivery(plan, updated, gate),
            "deliveryMode": "EXPLICIT_SINGLE_ATTEMPT"}


def stop_paths(root):
    root = Path(root); harness = root.parent; ops = harness.parent.parent
    return [p / "STOP" for p in (root, harness, harness.parent, ops)] + [
        ops / name / "STOP" for name in ("rilascio", "officina", "queue", "oggi", "engineering")]


def main():
    mode = transport_mode(sys.argv[1:], os.environ.get("PAPERCLIP_RUN_ID"))
    if mode == "version":
        print("cric-model-report-v4/20261211"); return 0
    delivery_only = mode == "delivery"
    dc.require(HERE.parent.name == "harness-v2", "reviewed harness location required")
    contract, binding, config = (read_json(HERE / name) for name in
                                ("model-contract.json", "model-binding.json", "live-config.json"))
    verify = lambda: verify_package(HERE, binding, contract, config)
    broker = verify()
    pilot_profile.bind_assignment(contract)
    br.configure_profile(pilot_profile.ROLE)
    br.validate_config(config)
    run_id = os.environ.get("PAPERCLIP_RUN_ID", "")
    dc.require(dc.valid_uuid(run_id) and os.environ.get("PAPERCLIP_AGENT_ID") == pilot_profile.PRODUCER,
               "managed run identity is missing")
    with (HERE / "entrypoint.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        lease = dc.claim_launch_lease(HERE / "leases", binding["contractSHA256"], run_id, br.now())
        attempts = HERE / "native-spool" / run_id
        attempts.mkdir(parents=True, exist_ok=True)
        attempt = attempts / f"attempt-{len(list(attempts.iterdir())) + 1:03d}"
        attempt.mkdir(mode=0o700)
        client = NativeOnly(contract, run_id, attempt)
        snapshots = SnapshotReader(client, contract, binding, HERE, lease, verify)
        run_dir = HERE / "model-spool" / run_id
        try:
            if not delivery_only:
                # No provider client/key is constructed in delivery-only mode.
                transport = br.FixedHttp(os.environ.get("OPENAI_API_KEY"),
                                         os.environ.get("PAPERCLIP_API_KEY"), run_id)
                runner = ReportRunner(config, broker, transport.native_get, transport.provider,
                    HERE / "model-spool", stop_paths=stop_paths(HERE), contract=contract,
                    contract_sha256=binding["contractSHA256"], snapshot_reader=snapshots)
                runner.run()
            outcome = deliver_existing(run_dir, config, contract, binding["contractSHA256"],
                client, snapshots, HERE / "delivery-state" / run_id)
            # No second usage event: the retained runner emitted the actual aggregate once.
            summary = {k: v for k, v in outcome.items() if k != "document"}
            summary.update(recordedAt=br.stamp(), nativeRunCompletion="OBSERVE_AFTER_PROCESS_EXIT")
            br.immutable(attempt / "result.json", summary)
            print(json.dumps({"type": "item.completed", "item": {"type": "agent_message",
                              "text": json.dumps(summary, ensure_ascii=False)}}, ensure_ascii=False), flush=True)
            return 0
        except Exception as error:
            br.immutable(attempt / "failure.json", {"recordedAt": br.stamp(),
                "errorType": type(error).__name__, "modelResultPresent": (run_dir / "result.json").exists(),
                "automaticRetry": False, "action": "COORDINATOR_RECONCILIATION_REQUIRED"})
            raise


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(json.dumps({"type": "turn.failed", "error": {
            "message": "Bounded report stopped: " + type(error).__name__ + "; inspect immutable receipts, no automatic retry"}}), flush=True)
        raise SystemExit(2)
