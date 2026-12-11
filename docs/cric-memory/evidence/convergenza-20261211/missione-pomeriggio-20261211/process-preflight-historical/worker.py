"""Verify the frozen Diary QA receipts and close one dedicated Paperclip issue."""
import datetime as dt
import hashlib
import http.client
import json
import os
from pathlib import Path
import socket
import sys
import uuid


HOST = "127.0.0.1"
PORT = 3100
PARENT = "c0a8b080-d1b5-477b-a458-25395990c25c"
PROJECT = "090d98eb-333b-4bba-8c95-236e8fd27dae"
COMPANY = "f481b77b-34ab-40a9-8e1d-5d7456b74dbd"
DEADLINE = dt.datetime.fromisoformat("2026-12-11T22:59:00+00:00")
DOCUMENT = "hosted-preflight-receipt"
FILES = (
    "preview-source-binding.json",
    "reviewed-migration.json",
    "synthetic-grants.json",
    "hosted-c2-receipt.json",
    "hosted-c2-browser-receipt.json",
    "rollback-compatibility-receipt.json",
    "production-invariant.json",
)
ENV = ("PAPERCLIP_AGENT_ID", "PAPERCLIP_RUN_ID", "PAPERCLIP_API_KEY")


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def guard(event, args):
    if event == "socket.connect" and args[1] != (HOST, PORT):
        raise PermissionError("only the Paperclip loopback listener is allowed")
    if event == "socket.getaddrinfo" and args[:2] != (HOST, PORT):
        raise PermissionError("only the numeric Paperclip loopback listener is allowed")
    if event in ("socket.bind", "socket.sendto", "socket.sendmsg", "socket.gethostbyname",
                 "socket.gethostbyaddr", "socket.getnameinfo", "subprocess.Popen", "os.system",
                 "os.exec", "os.fork", "os.forkpty", "os.posix_spawn", "ctypes.dlopen"):
        raise PermissionError("network listeners, process launch, and native extensions are disabled")
    if event == "socket.__new__" and args[1:3] != (socket.AF_INET, socket.SOCK_STREAM):
        raise PermissionError("only IPv4 loopback HTTP is allowed")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(payload):
    return json.dumps(payload, sort_keys=True, ensure_ascii=False, indent=2).encode() + b"\n"


def write_once(path, payload):
    with open(path, "xb", opener=private_open) as output:
        output.write(encode(payload))
        output.flush()
        os.fsync(output.fileno())


def private_open(name, flags):
    return os.open(name, flags | os.O_NOFOLLOW, 0o600)


def fence(folder, deadline):
    require(dt.datetime.now(dt.timezone.utc) < deadline <= DEADLINE, "contract expired")
    require(not (folder / "STOP").exists(), "operator stop")


def uuid_id(value):
    require(isinstance(value, str) and str(uuid.UUID(value)) == value, "invalid native identity")
    return value


def request(key, run_id, method, path, body=None):
    headers = {
        "Accept": "application/json",
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
        "Origin": f"http://{HOST}:{PORT}",
        "X-Paperclip-Run-Id": run_id,
    }
    connection = http.client.HTTPConnection(HOST, PORT, timeout=5)
    try:
        connection.request(method, path, body=encode(body) if body is not None else None, headers=headers)
        reply = connection.getresponse()
        raw = reply.read(500_001)
        require(reply.status in (200, 201) and len(raw) <= 500_000,
                f"native {method} returned HTTP {reply.status}")
        return json.loads(raw)
    finally:
        connection.close()


def verify_receipts(folder, contract):
    pins = contract["receipts"]
    require(set(pins) == set(FILES), "receipt set differs")
    receipts = []
    for name in FILES:
        raw = (folder / name).read_bytes()
        require(digest(raw) == pins[name], f"receipt pin differs for {name}")
        receipts.append(json.loads(raw))
    source, migration, grants, api, browser, rollback, production = receipts
    expected = contract["sourceSHA"]
    require(source["source_sha"] == migration["source"] == grants["source"] == api["commit"]
            == browser["commit"] == expected and source["result"] == "PASS", "candidate source differs")
    preview = contract["previewID"]
    require(api["previewId"] == browser["previewId"] == grants["previewId"] == preview, "preview differs")
    require(migration["archive"] == grants["archive"] == api["archive"] == browser["archive"]
            == "collaudo" and migration["legacyRowsUnchanged"] is True
            and migration["hostedSeedUnchanged"] is True and migration["schemaAfter"] == 6
            and grants["createdSyntheticIdentities"] == 2, "collaudo setup differs")
    require(api["crossIdentityReadIsolated"] and api["originalAttemptUnchanged"]
            and api["separateRetestRun"] and api["legacyDiaryV1AndV2EqualExcludingNow"]
            and api["rejected"] == {"anonymous": 401, "staleSession": 409, "foreignIdentity": 404,
                                    "invalidStatus": 400}, "hosted API tests incomplete")
    require(browser["deferredVisibleAfterReload"] and browser["deferredVisibleAfterNewUiLogin"]
            and browser["activeVisibleAfterReload"] and browser["pageErrors"] == 0
            and api["modelRequests"] == browser["modelRequests"] == 0, "hosted browser tests incomplete")
    require(rollback["schema"] == 6 and rollback["initializeCalls"] == rollback["archiveWrites"] == 0
            and all(rollback[name] == 200 for name in ("health", "authenticatedState", "diaryV1", "diaryV2"))
            and production["archive"] == "production" and production["matchesPreflightBackup"] is True,
            "rollback or production observation differs")
    return f"""# Collaudo hosted del Diario C2

La revisione `{expected}` è stata verificata sul deployment Preview `{preview}`.
Gli scenari API e browser hanno confermato rinvio, ripresa, nuova sessione, idempotenza
e separazione dei due profili sintetici C2 in collaudo.

Lo schema 6 di collaudo conserva le tabelle preesistenti. Il codice pubblico
precedente ha servito health, sessione e diario v1/v2 su una copia immutabile dello
schema 6. La lettura post-collaudo di produzione rileva la revisione
{production["revision"]} con SHA-256 `{production["sha256"]}` identico al backup.

Questo worker ha verificato le ricevute locali e usa soltanto l'API Paperclip
su loopback. La decisione di rilascio rimane al coordinatore.

## Ricevute verificate

""" + "".join(f"- {name} · `{pins[name]}`\n" for name in FILES)


def validate_run(run, agent_id, issue_id, run_id):
    context = run.get("contextSnapshot") or {}
    require(run["id"] == run_id and run["agentId"] == agent_id and run["status"] == "running"
            and run["invocationSource"] == "assignment"
            and issue_id in (run.get("issueId"), context.get("issueId")), "unexpected run or wake source")


def validate_issue(issue, identity):
    issue_id, agent_id, identifier = identity
    require(issue["id"] == issue_id and issue["companyId"] == COMPANY and issue["projectId"] == PROJECT
            and issue["parentId"] == PARENT and issue["identifier"] == identifier
            and issue["assigneeAgentId"] == agent_id and not issue["blocks"] and not issue["blockedBy"]
            and not issue.get("assigneeAdapterOverrides") and not issue.get("watchdog")
            and not issue.get("scheduledRetry") and not issue.get("monitorNextCheckAt"),
            "issue scope or scheduling differs")


def run_worker(folder, expected_contract_sha, native_env, native=request):
    contract_raw = (folder / "contract.json").read_bytes()
    require(digest(contract_raw) == expected_contract_sha, "contract pin differs")
    contract = json.loads(contract_raw)
    deadline = dt.datetime.fromisoformat(contract["expiresAt"])
    fence(folder, deadline)
    run_id = uuid_id(native_env["PAPERCLIP_RUN_ID"])
    agent_id = uuid_id(native_env["PAPERCLIP_AGENT_ID"])
    issue_id = uuid_id(contract["issueID"])
    require(agent_id == contract["agentID"] and contract["maxProviderUSD"] == "0",
            "contract ownership or cost differs")
    route = f"/api/issues/{issue_id}"
    document_route = f"{route}/documents/{DOCUMENT}"
    identity = issue_id, agent_id, contract["issueIdentifier"]
    native_key = native_env["PAPERCLIP_API_KEY"]

    def call(method, path, body=None):
        fence(folder, deadline)
        return native(native_key, run_id, method, path, body)

    issue = call("GET", route)
    validate_issue(issue, identity)
    if issue["status"] == "done":
        saved = json.loads((folder / "result.json").read_bytes())
        require(saved["statusBeforeExit"] == "done" and saved["issueId"] == issue_id,
                "terminal receipt not verified")
        return {"outcome": "already_settled", "issueId": issue_id, "providerInferenceRequests": 0}
    validate_run(call("GET", f"/api/heartbeat-runs/{run_id}"), agent_id, issue_id, run_id)
    require(issue["status"] in ("todo", "in_progress"), "issue has unexpected status")
    body = verify_receipts(folder, contract)
    write_once(folder / "claim.json", {"issueId": issue_id, "runId": run_id})
    checked = call("POST", route + "/checkout", {"agentId": agent_id, "expectedStatuses": ["todo", "in_progress"]})
    require(checked["status"] == "in_progress" and checked["checkoutRunId"] == run_id,
            "native run does not own checkout")
    document = call("PUT", document_route, {
        "title": "Ricevuta del collaudo hosted del Diario C2",
        "format": "markdown",
        "body": body,
        "baseRevisionId": None,
        "changeSummary": "Verifica delle ricevute congelate e consegna prima dell'uscita",
    })
    readback = call("GET", document_route)
    require(readback["id"] == document["id"] and readback["body"] == body, "document readback differs")
    parent = call("GET", f"/api/issues/{PARENT}")
    require(parent["status"] == "backlog" and not parent["assigneeAgentId"] and not parent["assigneeUserId"],
            "parent became wake-eligible")
    before_terminal = call("GET", route)
    validate_issue(before_terminal, identity)
    require(before_terminal["status"] == "in_progress" and before_terminal["checkoutRunId"] == run_id,
            "checkout changed before terminal transition")
    changed = call("PATCH", route, {"status": "done"})
    require(changed["status"] == "done" and call("GET", route)["status"] == "done", "terminal readback differs")
    result = {
        "outcome": "delivered",
        "issueId": issue_id,
        "runId": run_id,
        "statusBeforeExit": "done",
        "documentId": document["id"],
        "documentSHA256": digest(body.encode()),
        "providerInferenceRequests": 0,
        "providerMetadataRequests": 0,
    }
    write_once(folder / "result.json", result)
    return result


if __name__ == "__main__":
    os.umask(0o077)
    try:
        require(bool(sys.flags.isolated and sys.flags.no_site) and len(sys.argv) == 2,
                "isolated interpreter and contract pin expected")
        native_env = {name: os.environ[name] for name in ENV}
        os.environ.clear()
        sys.addaudithook(guard)
        result = run_worker(Path(__file__).resolve().parent, sys.argv[1], native_env)
        print(encode(result).decode(), end="", flush=True)
    except Exception as error:
        safe = str(error) if isinstance(error, RuntimeError) else type(error).__name__
        print(json.dumps({"outcome": "failed_closed", "reason": safe}), file=sys.stderr, flush=True)
        sys.exit(2)
