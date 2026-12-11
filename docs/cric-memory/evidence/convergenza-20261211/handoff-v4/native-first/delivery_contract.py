"""Offline candidate, 2026-12-11: report delivery is not product acceptance.

No HTTP client, model SDK, scheduler, agent edit or executable entrypoint lives
here. A reviewed launcher must supply fresh native snapshots and a bounded
provider callback. Existing v2/v3 runners and historical runs stay immutable.
"""
from __future__ import annotations

import copy
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import uuid
from dataclasses import dataclass
from typing import Callable


class Rejected(RuntimeError):
    """A delivery contract does not justify starting or continuing work."""


def require(condition, message):
    if not condition:
        raise Rejected(message)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def timestamp(value):
    parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(parsed.tzinfo is not None, "timestamp must have a timezone")
    return parsed


def valid_uuid(value):
    try:
        return str(uuid.UUID(value)) == value
    except (ValueError, TypeError, AttributeError):
        return False


def sha256(value):
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


GATE_FIELDS = ("id", "companyId", "projectId", "status", "statusVersion",
               "assigneeAgentId", "assigneeUserId", "reviewPolicy",
               "executionPolicy", "executionState")


def gate_fingerprint(gate):
    require(all(key in gate for key in GATE_FIELDS), "gate snapshot is incomplete")
    return digest({key: gate[key] for key in GATE_FIELDS})


@dataclass(frozen=True)
class Admission:
    contract_sha256: str
    run_id: str
    report_issue_id: str
    gate_issue_id: str
    gate_fingerprint: str
    observed_at: str


def claim_launch_lease(directory, contract_sha256, run_id, now):
    """One native run per reviewed contract; never reset an old lease automatically."""
    require(sha256(contract_sha256) and valid_uuid(run_id) and now.tzinfo is not None, "invalid launch lease identity")
    directory = Path(directory)
    directory.mkdir(mode=0o700,parents=True,exist_ok=True)
    target = directory / (contract_sha256 + '.lease.json')
    record = {'contractSHA256':contract_sha256,'runId':run_id,'claimedAt':now.isoformat()}
    try:
        fd = os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    except FileExistsError:
        prior = json.loads(target.read_text())
        require(prior.get('contractSHA256') == contract_sha256 and prior.get('runId') == run_id, 'contract already claimed by another run; coordinator reconciliation required')
        return prior
    with os.fdopen(fd,'wb') as stream:
        stream.write(canonical(record)+b'\n');stream.flush();os.fsync(stream.fileno())
    handle = os.open(directory,os.O_RDONLY)
    try: os.fsync(handle)
    finally: os.close(handle)
    return record


def assert_document_absent(contract, snapshot, now):
    observation = snapshot.get('reportDocumentState') or {}
    expected = '/api/issues/' + contract['reportIssueId'] + '/documents/report'
    require(observation.get('path') == expected and observation.get('status') == 404, 'report document is not confirmed absent; no blind overwrite')
    require(0 <= (now - timestamp(observation['observedAt'])).total_seconds() <= 30, 'document absence observation is stale')


def preflight(contract, expected_contract_sha256, snapshot, now):
    """Fail closed before each provider request; does not create review paths.

    `snapshot` contains actual native run/issue/agent observations. It is not a
    worker-authored assertion. Collection and native admission are deliberately
    not implemented in this isolated candidate and require root's review.
    """
    require(digest(contract) == expected_contract_sha256, "contract differs from the reviewed launch binding")
    require(contract.get("schema") == "cric.report-delivery.v4", "unsupported contract schema")
    require(contract.get("mode") == "report_only", "native review handoff is not implemented")
    require(contract.get("workMode") in ("model_report", "delivery_probe"), "unsupported producer mode")
    require(contract.get("deliverable") == "bounded_report", "a product feature is not a report-only task")
    require(contract.get("issueScope") == "board", "only an explicitly bound board issue is supported")
    for key in ("id", "companyId", "projectId", "producerAgentId", "reportIssueId", "finalGateIssueId"):
        require(valid_uuid(contract.get(key)), "invalid contract identity: " + key)
    require(contract["reportIssueId"] != contract["finalGateIssueId"], "report task cannot be the final gate")
    require(now.tzinfo is not None, "clock must have a timezone")
    require(timestamp(contract["issuedAt"]) <= now < timestamp(contract["expiresAt"]), "contract is not current")
    require(timestamp(contract["newIssueNotBefore"]) <= timestamp(contract["issuedAt"]), "new-task boundary cannot follow contract issuance")
    for key in ("inputManifestSHA256", "entrypointSHA256", "reportDescriptionSHA256", "finalGateFingerprint"):
        require(sha256(contract.get(key)), "missing pinned digest: " + key)
    require(0 <= (now - timestamp(snapshot["observedAt"])).total_seconds() <= 30, "native observations are stale or from the future")

    run, task, gate, launcher = (snapshot[key] for key in ("run", "reportIssue", "finalGate", "launcher"))
    require(run.get("status") == "running" and run.get("runtimeMode") == "legacy", "only an active legacy adapter run is supported; native runs require paperclip_finish")
    require(valid_uuid(run.get("id")), "invalid native run id")
    require(run.get("companyId") == contract["companyId"] and run.get("agentId") == contract["producerAgentId"], "native producer identity differs")
    require(run.get("issueId") == contract["reportIssueId"], "native run belongs to another task")
    require((run.get("contextSnapshot") or {}).get("projectId") == contract["projectId"], "native run belongs to another project")

    # A wrapper pinned to a historical ticket cannot become a generic controller.
    require(launcher.get("kind") == "cric-report-delivery-v4" and launcher.get("issueId") == contract["reportIssueId"], "launcher is bound to another task")
    require(launcher.get("agentId") == contract["producerAgentId"] and launcher.get("contractSHA256") == expected_contract_sha256, "launcher identity or contract differs")
    require(launcher.get("entrypointSHA256") == contract["entrypointSHA256"], "launcher executable differs")
    require(contract.get('dispatchMode') == 'single_explicit', 'only one explicitly prepared native dispatch is supported')
    require(launcher.get("timerEnabled") is False and launcher.get("wakeOnDemand") is True and launcher.get('maxConcurrentRuns') == 1, "native launcher is not prepared for one explicit run")
    lease = launcher.get('lease') or {}
    require(lease.get('contractSHA256') == expected_contract_sha256 and lease.get('runId') == run['id'], 'one-shot launch lease is missing or belongs to another run')

    require(task.get("id") == contract["reportIssueId"] and task.get("companyId") == contract["companyId"] and task.get("projectId") == contract["projectId"], "report task scope differs")
    require(task.get("scope") == contract["issueScope"] and task.get("status") == "in_progress", "report task is not board work in progress")
    require(task.get("assigneeAgentId") == contract["producerAgentId"] and task.get("assigneeUserId") is None, "report task ownership differs")
    require(timestamp(task["createdAt"]) >= timestamp(contract["newIssueNotBefore"]), "an old task cannot be relabelled report-only")
    require(task.get("title") == contract["reportTitle"] and task["title"].startswith("Rapporto · "), "broad feature ticket cannot be closed as a report")
    description = task.get("description")
    require(isinstance(description, str) and hashlib.sha256(description.encode()).hexdigest() == contract["reportDescriptionSHA256"], "report acceptance scope changed")
    require("cric-delivery-v4:" + contract["id"] in description, "explicit report-delivery binding is absent")
    require(task.get("parentId") is None and task.get("blockedBy") == [] and task.get("blocks") == [], "report task must not unblock or wake dependent work")
    require(task.get("executionPolicy") in (None, {}) and task.get("executionState") in (None, {}), "existing execution or quality-review policy must be preserved, not reclassified")
    require(task.get("reviewPolicy") in (None, "anyone"), "report task has a review eligibility constraint")

    require(gate.get("id") == contract["finalGateIssueId"] and gate.get("companyId") == contract["companyId"] and gate.get("projectId") == contract["projectId"], "final gate scope differs")
    require(gate.get("status") in ("backlog", "todo", "in_progress", "blocked", "in_review"), "final gate is already terminal")
    require(bool(gate.get("assigneeAgentId") or gate.get("assigneeUserId")), "final gate has no recorded owner")
    require(gate_fingerprint(gate) == contract["finalGateFingerprint"], "final gate changed; coordinator must reassess the contract")
    return Admission(expected_contract_sha256, run["id"], task["id"], gate["id"], contract["finalGateFingerprint"], snapshot["observedAt"])


def call_bounded_provider(contract, expected_contract_sha256, snapshot_reader: Callable,
                          provider_call: Callable, now):
    """Admission precedes the callback. Existing budget/STOP guards still apply."""
    snapshot = snapshot_reader()
    admission = preflight(contract, expected_contract_sha256, snapshot, now)
    assert_document_absent(contract, snapshot, now)
    require(contract["workMode"] == "model_report", "a delivery probe must never invoke a provider")
    return admission, provider_call()


def plan_report_registration(contract, admission, snapshot, report_bytes, now):
    """Prepare an initial write after a fresh 404; native conflict behaviour still applies."""
    fresh = preflight(contract, admission.contract_sha256, snapshot, now)
    assert_document_absent(contract, snapshot, now)
    require(fresh.run_id == admission.run_id, "run changed before document registration")
    require(isinstance(report_bytes, bytes) and 300 <= len(report_bytes) <= 524288, "report document size is outside the contract")
    text = report_bytes.decode('utf-8')
    return {"method":"PUT", "path":"/api/issues/" + admission.report_issue_id + "/documents/report",
            "body":{"title":contract['reportTitle'],"format":"markdown","body":text,
                    "changeSummary":"Consegna circoscritta del rapporto; il gate finale resta separato.","baseRevisionId":None}}


def plan_delivery(contract, admission, snapshot, artifact, report_bytes, now):
    """Return a narrow candidate PATCH, never execute it or change the final gate."""
    fresh = preflight(contract, admission.contract_sha256, snapshot, now)
    require(fresh.run_id == admission.run_id and fresh.gate_fingerprint == admission.gate_fingerprint, "run or final gate changed during model work")
    require(isinstance(report_bytes, bytes) and len(report_bytes.strip()) >= 300, "report bytes are missing or incomplete")
    report_sha = hashlib.sha256(report_bytes).hexdigest()
    if contract["workMode"] == "model_report":
        require(artifact.get("modelState") == "completed" and artifact.get("usageReconciled") is True, "model result or usage still needs reconciliation")
        model_state = "completed"
        producer_text = "L’elaborazione del modello è completata e il rapporto è disponibile. "
    else:
        require(artifact.get("modelState") == "not_requested" and type(artifact.get("providerRequests")) is int and artifact["providerRequests"] == 0, "delivery probe must retain zero provider calls")
        model_state = "not_requested"
        producer_text = "Questo rapporto è una prova deterministica della consegna; nessun modello è stato richiesto. "
    require(artifact.get("runId") == admission.run_id and artifact.get("issueId") == admission.report_issue_id, "artifact belongs to another run or task")
    require(artifact.get("inputManifestSHA256") == contract["inputManifestSHA256"] and artifact.get("reportSHA256") == report_sha, "artifact or input changed")
    # Verify a GET of the registered native document, not a local-file assertion.
    document = artifact.get("document") or {}
    require(document.get("issueId") == admission.report_issue_id and document.get("companyId") == contract["companyId"], "registered report belongs to another task")
    require(document.get("key") == "report" and document.get("format") == "markdown", "registered deliverable is not the report")
    require(valid_uuid(document.get("id")) and valid_uuid(document.get("latestRevisionId")), "registered document has no exact revision")
    require(isinstance(document.get("body"), str) and document["body"].encode() == report_bytes, "registered report bytes differ")
    artifact_uri = "/api/issues/" + admission.report_issue_id + "/documents/report/revisions/" + document["latestRevisionId"]
    correlation = str(uuid.uuid5(uuid.NAMESPACE_URL, "cric-report-delivery-v4:" + admission.run_id + ":" + report_sha))
    comment = ("Consegna del solo rapporto, " + now.isoformat() + ".\n\n"
               "Artefatto registrato: " + artifact_uri + "\nSHA-256: " + report_sha + "\n\n"
               + producer_text +
               "Questa chiusura riguarda soltanto l’incarico di produrre il rapporto. "
               "Il gate finale " + admission.gate_issue_id + " resta invariato; "
               "la consegna non approva il prodotto e non autorizza un rilascio.")
    return {"method": "PATCH", "path": "/api/issues/" + admission.report_issue_id,
            "body": {"status": "done", "comment": comment, "commentClientRequestId": correlation,
                     "expectedExecutionPolicy": copy.deepcopy(snapshot["reportIssue"]["executionPolicy"])},
            "reportSHA256": report_sha, "runId": admission.run_id,
            "documentRevisionId": document["latestRevisionId"],
            "finalGateId": admission.gate_issue_id, "finalGateFingerprint": admission.gate_fingerprint,
            "outcomes": {"model": model_state, "artifact": "REGISTERED_BYTES_VERIFIED", "nativeDelivery": "NOT_EXECUTED", "finalGate": "UNCHANGED"}}


def confirm_delivery(plan, response, final_gate):
    """Confirm an actual later response; no guessed success after timeouts."""
    require(response.get("id") == plan["path"].rsplit("/", 1)[1] and response.get("status") == "done", "native report delivery was not confirmed")
    require(gate_fingerprint(final_gate) == plan["finalGateFingerprint"], "final gate changed; do not claim invariant scope")
    return {**plan["outcomes"], "nativeDelivery": "CONFIRMED", "reportSHA256": plan["reportSHA256"]}


def safe_error(http_status, raw_body):
    """Keep useful native error evidence without persisting response content."""
    require(type(http_status) is int and isinstance(raw_body, bytes), "invalid error evidence")
    evidence = {"httpStatus": http_status, "bodySHA256": hashlib.sha256(raw_body).hexdigest(),
                "bodyBytes": len(raw_body), "responseBodyRetained": False, "retry": "COORDINATOR_RECONCILIATION_REQUIRED"}
    try:
        data = json.loads(raw_body[:8192])
        details = data.get("details") or data
        code = details.get("code")
        if code in {"invalid_issue_disposition", "invalid_review_interaction", "required_quality_review_incomplete", "execution_policy_changed", "issue_execution_lock_changed"}:
            evidence["code"] = code
        if details.get("missing") == "review_path":
            evidence["missing"] = "review_path"
    except (ValueError, TypeError, AttributeError):
        pass
    return evidence
