#!/Library/Frameworks/Python.framework/Versions/3.13/bin/python3
"""One native, zero-provider delivery probe; fixed loopback routes only.

Root must prepare the binding and native report ticket. This is not a model
runner, a scheduler, a general API client, or permission to close a product gate.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import http.client
import json
import os
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

if "--version" in sys.argv or "--help" in sys.argv:
    print("cric-native-report-delivery-probe/20261211")
    raise SystemExit(0)

import delivery_contract as dc

HERE = Path(__file__).resolve().parent


def now():
    return dt.datetime.now(ZoneInfo("Europe/Rome"))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def immutable(path, value):
    raw = dc.canonical(value) + b"\n"
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


class NativeOnly:
    def __init__(self, contract, run_id, directory):
        self.contract, self.run_id, self.directory = contract, run_id, directory
        self.key = os.environ.get("PAPERCLIP_API_KEY", "")
        dc.require(bool(self.key) and "\n" not in self.key and "\r" not in self.key,
                   "managed native credential is absent")
        self.sequence = 0
        issue = "/api/issues/" + contract["reportIssueId"]
        self.allowed = {
            ("GET", "/api/heartbeat-runs/" + run_id),
            ("GET", "/api/agents/" + contract["producerAgentId"]),
            ("GET", "/api/issues/" + contract["finalGateIssueId"]),
            ("GET", issue), ("PATCH", issue),
            ("GET", issue + "/documents/report"),
            ("PUT", issue + "/documents/report"),
        }

    def request(self, method, path, body=None, acceptable=(200,)):
        dc.require((method, path) in self.allowed, "native route outside bounded probe")
        if method == "GET":
            dc.require(body is None, "GET cannot contain a mutation body")
        if method == "PATCH":
            dc.require(set(body) == {"status", "comment", "commentClientRequestId", "expectedExecutionPolicy"}
                       and body["status"] == "done", "PATCH outside report delivery scope")
        if method == "PUT":
            dc.require(set(body) == {"title", "format", "body", "changeSummary", "baseRevisionId"}
                       and body["format"] == "markdown" and body["baseRevisionId"] is None,
                       "PUT outside initial report registration scope")
        self.sequence += 1
        record = {"at": now().isoformat(), "method": method, "path": path}
        if body is not None:
            record["bodySHA256"] = sha(dc.canonical(body))
        prefix = self.directory / f"http-{self.sequence:02d}"
        immutable(prefix.with_suffix(".intent.json"), record)
        connection = http.client.HTTPConnection("127.0.0.1", 3100, timeout=12)
        try:
            connection.request(method, path, body=None if body is None else dc.canonical(body),
                               headers={"Authorization": "Bearer " + self.key,
                                        "X-Paperclip-Run-Id": self.run_id,
                                        "Origin": "http://127.0.0.1:3100",
                                        "Content-Type": "application/json", "Accept": "application/json"})
            response = connection.getresponse()
            raw = response.read(4000001)
            result = {**record, "status": response.status, "responseBytes": len(raw),
                      "responseSHA256": sha(raw), "responseBodyRetained": False}
            if response.status not in acceptable:
                result["errorEvidence"] = dc.safe_error(response.status, raw)
            immutable(prefix.with_suffix(".result.json"), result)
            dc.require(len(raw) <= 4000000, "native response exceeds bounded size")
            dc.require(response.status in acceptable, "native request failed; inspect immutable receipt")
            return response.status, json.loads(raw)
        finally:
            connection.close()


def main():
    binding = json.loads((HERE / "probe-binding.json").read_text())
    contract = json.loads((HERE / "probe-contract.json").read_text())
    dc.require(contract["workMode"] == "delivery_probe", "this executable never runs a model")
    dc.require(dc.digest(contract) == binding["contractSHA256"], "contract changed")
    dc.require(sha(Path(__file__).read_bytes()) == contract["entrypointSHA256"], "probe code changed")
    dc.require(sha(Path(dc.__file__).read_bytes()) == binding["plannerSHA256"], "reviewed planner changed")
    manifest_raw = (HERE / "probe-input-manifest.json").read_bytes()
    dc.require(sha(manifest_raw) == contract["inputManifestSHA256"], "input manifest changed")
    manifest = json.loads(manifest_raw)
    for row in manifest["files"]:
        p = (HERE / "probe-inputs" / row["name"]).resolve()
        dc.require(p.is_relative_to((HERE / "probe-inputs").resolve()), "input leaves fixed archive")
        dc.require(sha(p.read_bytes()) == row["sha256"], "pinned input bytes changed")
    run_id = os.environ.get("PAPERCLIP_RUN_ID", "")
    dc.require(dc.valid_uuid(run_id) and os.environ.get("PAPERCLIP_AGENT_ID") == contract["producerAgentId"],
               "managed producer identity does not match")
    directory = HERE / "probe-spool" / run_id
    directory.mkdir(parents=True, mode=0o700, exist_ok=True)
    dc.require(not (directory / "started.json").exists(), "probe run already started; reconcile, do not replay")
    immutable(directory / "started.json", {"at": now().isoformat(), "runId": run_id,
                                          "contractSHA256": binding["contractSHA256"], "providerRequests": 0})
    lease = dc.claim_launch_lease(HERE / "probe-leases", binding["contractSHA256"], run_id, now())
    client = NativeOnly(contract, run_id, directory)

    def snapshot():
        _, run = client.request("GET", "/api/heartbeat-runs/" + run_id)
        _, task = client.request("GET", "/api/issues/" + contract["reportIssueId"])
        _, gate = client.request("GET", "/api/issues/" + contract["finalGateIssueId"])
        _, agent = client.request("GET", "/api/agents/" + contract["producerAgentId"])
        dc.require(agent["adapterType"] == "codex_local", "native adapter type changed")
        cfg = agent["adapterConfig"]
        dc.require(cfg["command"] == str(Path(__file__).resolve()) and cfg["cwd"] == str(HERE),
                   "native executable or working directory changed")
        hb = agent["runtimeConfig"]["heartbeat"]
        path = "/api/issues/" + contract["reportIssueId"] + "/documents/report"
        status, _ = client.request("GET", path, acceptable=(200, 404))
        return {"observedAt": now().isoformat(), "run": run, "reportIssue": task, "finalGate": gate,
                "launcher": {"kind": "cric-report-delivery-v4", "issueId": contract["reportIssueId"],
                             "agentId": agent["id"], "contractSHA256": binding["contractSHA256"],
                             "entrypointSHA256": sha(Path(cfg["command"]).read_bytes()),
                             "timerEnabled": hb["enabled"], "wakeOnDemand": hb["wakeOnDemand"],
                             "maxConcurrentRuns": hb["maxConcurrentRuns"], "lease": lease},
                "reportDocumentState": {"path": path, "status": status, "observedAt": now().isoformat()}}

    initial = snapshot()
    admission = dc.preflight(contract, binding["contractSHA256"], initial, now())
    dc.assert_document_absent(contract, initial, now())
    report = ("# Prova nativa della consegna di un rapporto\n\n" + now().isoformat() + " — Europe/Rome.\n\n"
              "Questa esecuzione è deterministica: nessun modello o provider è stato chiamato. "
              "Sono stati verificati gli hash dei documenti dello State Space alla revisione "
              + manifest["sourceCommit"] + ". Il controllo non interpreta né approva il loro contenuto.\n\n"
              "Il rapporto appartiene soltanto al nuovo ticket " + contract["reportIssueId"]
              + ". Il gate finale AND-283 rimane aperto, con proprietario, stato e policy fissati nel contratto. "
              "La registrazione del documento e la sua lettura sono passaggi distinti dal completamento del run. "
              "L’esito HTTP finale e la controprova di conflitto verranno registrati nelle ricevute immutabili.\n").encode()
    report_fd = os.open(directory / "report.md", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(report_fd, "wb") as report_stream:
        report_stream.write(report)
        report_stream.flush()
        os.fsync(report_stream.fileno())
    registration = dc.plan_report_registration(contract, admission, initial, report, now())
    immutable(directory / "registration-plan.json", registration)
    client.request(registration["method"], registration["path"], registration["body"], acceptable=(200, 201))
    _, document = client.request("GET", registration["path"])
    dc.require(document.get("body", "").encode() == report, "registered bytes differ")
    dc.require(document.get("key") == "report" and dc.valid_uuid(document.get("id"))
               and "lockedAt" in document and document["lockedAt"] is None,
               "conflict test requires the exact new unlocked report document")

    # This negative test is restricted to the new probe document. Never overwrite
    # a real report, native plan or historical task to test conflict handling.
    conflict_body = {**registration["body"], "body": report.decode() + "\nCONFLICT PROBE — this must not replace the first revision.\n"}
    status, _ = client.request("PUT", registration["path"], conflict_body, acceptable=(409,))
    _, after_conflict = client.request("GET", registration["path"])
    dc.require(after_conflict.get("body", "").encode() == report and
               after_conflict.get("latestRevisionId") == document.get("latestRevisionId") and
               after_conflict.get("id") == document["id"] and after_conflict.get("key") == "report",
               "conflict probe changed registered document")
    fresh = snapshot()
    artifact = {"modelState": "not_requested", "providerRequests": 0, "runId": run_id,
                "issueId": contract["reportIssueId"], "inputManifestSHA256": contract["inputManifestSHA256"],
                "reportSHA256": sha(report), "document": after_conflict}
    plan = dc.plan_delivery(contract, admission, fresh, artifact, report, now())
    immutable(directory / "delivery-plan.json", plan)
    _, updated = client.request(plan["method"], plan["path"], plan["body"])
    _, gate = client.request("GET", "/api/issues/" + contract["finalGateIssueId"])
    confirmed = dc.confirm_delivery(plan, updated, gate)
    receipt = {"recordedAt": now().isoformat(), "runId": run_id, "issueId": contract["reportIssueId"],
               "providerRequests": 0, "modelState": "not_requested", "outcomes": confirmed,
               "documentConflictStatus": status, "nativeRunCompletion": "OBSERVE_AFTER_PROCESS_EXIT",
               "httpRequests": client.sequence, "inputManifestSHA256": contract["inputManifestSHA256"]}
    immutable(directory / "result.json", receipt)
    print(json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": json.dumps(receipt, ensure_ascii=False)}}, ensure_ascii=False), flush=True)
    print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 0, "cached_input_tokens": 0, "output_tokens": 0}}), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        run_id = os.environ.get("PAPERCLIP_RUN_ID", "")
        failure_dir = HERE / "probe-spool" / run_id
        if dc.valid_uuid(run_id) and failure_dir.is_dir() and not (failure_dir / "failure.json").exists():
            immutable(failure_dir / "failure.json", {"recordedAt": now().isoformat(),
                                                     "errorType": type(error).__name__,
                                                     "status": "COORDINATOR_RECONCILIATION_REQUIRED",
                                                     "providerRequests": 0, "automaticRetry": False})
        print(json.dumps({"type": "turn.failed", "error": {"message": "Native zero-cost delivery probe stopped: " + type(error).__name__ + "; coordinator reconciliation required."}}), flush=True)
        raise SystemExit(2)
