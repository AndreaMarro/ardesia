#!/Library/Frameworks/Python.framework/Versions/3.13/bin/python3
"""Verify an existing AND-291 diagnostic handoff before the worker exits."""
import datetime as dt
import json
import os
from pathlib import Path
import sys
import uuid

from native_catalog_probe import once, require, sha
from native_handoff_probe import read_native, write_native
from transport_argv import transport_mode
from assignment_wake import is_initial_assignment_run


HERE = Path(__file__).resolve().parent
ISSUE = "cc1bc8b6-8cc4-4e4f-85f1-b40d1a5de1eb"
AGENT = "cd239dc3-848b-4cb7-98ee-57bb96c695cb"
DOCUMENT = "terminal-handoff-proof"
BASELINE_282 = "/api/issues/175a5335-13dd-4e1d-931e-073c32d0c317/documents/mission-20261211-https-baseline"


def main():
    if sys.argv[1:] == ["--version"]:
        print("cric-native-terminal-handoff/20261211.1")
        return
    run_id = os.environ.get("PAPERCLIP_RUN_ID", "")
    require(str(uuid.UUID(run_id)) == run_id and os.environ.get("PAPERCLIP_AGENT_ID") == AGENT,
            "unexpected native identity")
    require(sys.argv[1:] and transport_mode(sys.argv[1:], run_id) == "model", "unexpected transport")
    contract = json.loads((HERE / "handoff-contract.json").read_bytes())
    now = dt.datetime.now(dt.timezone.utc)
    require(now < dt.datetime.fromisoformat(contract["expiresAt"]), "contract expired")
    require(not any((folder / "STOP").exists() for folder in (HERE, HERE.parent, HERE.parent.parent)), "STOP present")
    for name, digest in contract["package"].items():
        require(Path(name).name == name and sha(HERE / name) == digest, "package pin changed")
    key = os.environ.get("PAPERCLIP_API_KEY")
    require(key, "native connection missing")
    headers = {"Accept": "application/json", "Content-Type": "application/json", "Authorization": "Bearer " + key,
               "Origin": "http://127.0.0.1:3100", "X-Paperclip-Run-Id": run_id}
    path = "/api/issues/" + ISSUE
    document_route = path + "/documents/" + DOCUMENT
    run = read_native("/api/heartbeat-runs/" + run_id, headers)
    issue = read_native(path, headers)
    require(contract["issueId"] == ISSUE and contract["agentId"] == AGENT
            and run["id"] == run_id and is_initial_assignment_run(run, contract)
            and issue["status"] == "in_progress" and issue["assigneeAgentId"] == AGENT
            and issue["identifier"] == "AND-291", "assignment mismatch")
    once(HERE / "claimed.json", {"runId": run_id, "claimedAt": now.isoformat()})
    baseline = read_native(BASELINE_282, headers)
    previous = read_native(path + "/documents/runtime-preflight", headers)
    require(baseline["id"] == contract["baseline"]["nativeDocumentId"]
            and baseline["latestRevisionId"] == contract["baseline"]["nativeRevisionId"]
            and previous["id"] == contract["baseline"]["catalogDocumentId"], "reference receipt changed")
    receipt = {"runId": run_id, "issueId": ISSUE, "at": now.isoformat(), "providerInferenceRequests": 0,
               "providerMetadataRequests": 0, "pins": contract["baseline"], "handoffTarget": "done",
               "previousDiagnosticPreserved": True, "due": contract["expiresAt"]}
    once(HERE / "handoff-candidate.json", receipt)
    body = (
        "# AND-291 · Controprova della chiusura prima dell’uscita\n\n"
        "Il worker ha verificato la ricevuta del catalogo originario e la revisione della baseline HTTPS "
        "di AND-282. Il rapporto originario e gli eventi contabili restano conservati.\n\n"
        "La causa osservata per il secondo avvio era issue.deliberate_wait_disposition_repair. "
        "Questa revisione usa un nuovo contratto a singolo riscatto. Il worker deposita il documento, "
        "ne rilegge i byte e chiude AND-291 prima di registrare il terminale del run. "
        "Al coordinatore spettano il controllo del run finale e l’osservazione della coda.\n\n"
        "Questa operazione è deterministica e usa soltanto l’API locale di Paperclip. "
        "La baseline di AND-282 è letta senza modificare il ticket o i gate di revisione.\n\n"
        "Digest della ricevuta `" + sha(HERE / "handoff-candidate.json") + "`.\n"
    )
    document = write_native("PUT", document_route, {"title": "Ricevuta della consegna terminale", "format": "markdown",
                            "body": body, "changeSummary": "Chiusura della prova prima dell’uscita",
                            "baseRevisionId": None}, headers, (200, 201))
    require(read_native(document_route, headers)["body"] == body, "native document differs")
    changed = write_native("PATCH", path, {"status": "done"}, headers, (200,))
    require(changed["status"] == "done" and read_native(path, headers)["status"] == "done",
            "terminal disposition was not saved")
    receipt.update(documentId=document["id"], artifactReadBack=True, statusBeforeExit="done")
    once(HERE / "result.json", receipt)
    print(json.dumps({"type": "item.completed", "item": {"type": "agent_message",
                      "text": "Ricevuta riletta e AND-291 chiuso prima del termine del run. "
                              "SHA256 " + sha(HERE / "result.json")}}), flush=True)
    print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 0, "cached_input_tokens": 0,
                      "output_tokens": 0}}), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        message = str(error) if isinstance(error, RuntimeError) else type(error).__name__
        print(json.dumps({"type": "turn.failed", "error": {"message": "Native handoff: " + message}}), flush=True)
        sys.exit(2)
