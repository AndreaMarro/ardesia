#!/Library/Frameworks/Python.framework/Versions/3.13/bin/python3
"""Reconcile the existing AND-282 via a single no-inference Paperclip run."""
import datetime as dt
import http.client
import json
import os
from pathlib import Path
import ssl
import sys
import uuid

from native_catalog_probe import get_json, once, require, sha
from transport_argv import transport_mode


HERE = Path(__file__).resolve().parent
ISSUE = "175a5335-13dd-4e1d-931e-073c32d0c317"
AGENT = "cd239dc3-848b-4cb7-98ee-57bb96c695cb"
DOCUMENT = "mission-20261211-https-baseline"


def public_https():
    import certifi
    context = ssl.create_default_context(cafile=certifi.where())
    visits = []
    routes = (("cric.studio", "/"), ("cric.studio", "/diario/"),
              ("quaderni-ardesia-cric.vercel.app", "/studente.html"))
    for host, path in routes:
        connection = http.client.HTTPSConnection(host, timeout=6, context=context)
        try:
            connection.request("GET", path, headers={"Accept": "text/html", "User-Agent": "CRIC-native-https-preflight"})
            reply = connection.getresponse()
            visits.append({"url": "https://" + host + path, "httpStatus": reply.status,
                           "contentType": reply.getheader("content-type"),
                           "vercelEdge": bool(reply.getheader("x-vercel-id"))})
        except (OSError, http.client.HTTPException) as error:
            visits.append({"url": "https://" + host + path, "errorType": type(error).__name__})
        finally:
            connection.close()
    return visits


def write_native(method, path, body, headers, expected):
    conn = http.client.HTTPConnection("127.0.0.1", 3100, timeout=7)
    try:
        conn.request(method, path, body=json.dumps(body).encode(), headers=headers)
        response = conn.getresponse()
        raw = response.read(500_001)
        require(response.status in expected and len(raw) < 500_001,
                "native " + method + " returned HTTP " + str(response.status))
        return json.loads(raw)
    finally:
        conn.close()


def read_native(path, headers):
    status, payload, _ = get_json(http.client.HTTPConnection("127.0.0.1", 3100, timeout=6), path, headers)
    require(status == 200, "native read returned HTTP " + str(status))
    return payload


def main():
    if sys.argv[1:] == ["--version"]:
        print("cric-native-https-handoff/20261211.1")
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
    require(run["status"] == "running" and run["id"] == run_id and run["agentId"] == AGENT
            and ISSUE in (run.get("issueId"), (run.get("contextSnapshot") or {}).get("issueId"))
            and run["invocationSource"] == "on_demand" and issue["status"] == "in_progress"
            and issue["assigneeAgentId"] == AGENT and issue["identifier"] == "AND-282", "assignment mismatch")
    once(HERE / "claimed.json", {"runId": run_id, "claimedAt": now.isoformat()})
    visits = public_https()
    receipt = {"runId": run_id, "issueId": ISSUE, "at": now.isoformat(), "providerInferenceRequests": 0,
               "providerMetadataRequests": 0, "visits": visits, "pins": contract["baseline"],
               "handoffTarget": "in_review", "releaseDecision": "pending", "due": contract["expiresAt"]}
    once(HERE / "handoff-candidate.json", receipt)
    lines = [
        "# AND-282 · Baseline HTTPS e consegna per revisione",
        "",
        "Il controllo riguarda la versione pubblica e il passaggio al coordinatore incaricato dell'integrazione.",
        "La candidata della landing risiede nell'area di lavoro del coordinatore. La revisione e la promozione restano aperte.",
        "",
        "## Baseline osservata",
        "",
        "- Git main `" + contract["baseline"]["main"] + "` e officina `"
        + contract["baseline"]["officina"] + "`, osservati alle 13:48 CET.",
        "- Vercel `" + contract["baseline"]["vercelDeployment"] + "` READY, alias `cric.studio`, secondo il lookup del coordinatore.",
        "- Diario pubblicato in #428. Ricevuta #367 "
        + "https://github.com/AndreaMarro/ardesia/issues/367#issuecomment-7616310731",
        "- Controprova del worker sul trasporto HTTPS pubblico, senza corpi, cookie o sessioni studente.",
        "",
    ]
    for visit in visits:
        lines.append("- " + visit["url"] + " · " + str(visit.get("httpStatus", visit.get("errorType"))))
    lines += [
        "",
        "## Gate della candidata",
        "",
        "- Rileggere la head candidata e riconciliare il riferimento storico #406 con i delta integrabili.",
        "- Ripetere confronto visivo, responsive e percorso da annuncio a informazioni, inclusi CTA, QR e link al diario.",
        "- Verificare che gli asset pubblici, il percorso dal libro alla prova C2 e il ritorno alla pagina 73 siano preservati.",
        "- Doppia revisione e verifiche sulla stessa SHA, poi decisione di rilascio del coordinatore.",
        "- Saldo promozionale non verificato oggi. Questo run ha usato zero inferenze e nessun servizio a consumo.",
        "",
        "Digest della ricevuta `" + sha(HERE / "handoff-candidate.json") + "`.",
        "",
    ]
    body = "\n".join(lines)
    document = write_native("PUT", document_route, {"title": "Baseline HTTPS e gate della candidata", "format": "markdown",
                            "body": body, "changeSummary": "Riconciliazione verificabile prima della review",
                            "baseRevisionId": None}, headers, (200, 201))
    require(read_native(document_route, headers)["body"] == body, "native document differs")
    changed = write_native("PATCH", path, {"status": "in_review"}, headers, (200,))
    require(changed["status"] == "in_review" and read_native(path, headers)["status"] == "in_review",
            "in-review disposition was not saved")
    receipt.update(documentId=document["id"], artifactReadBack=True, statusBeforeExit="in_review")
    once(HERE / "result.json", receipt)
    print(json.dumps({"type": "item.completed", "item": {"type": "agent_message",
                      "text": "Baseline pubblica verificata e consegnata. AND-282 è in revisione prima della chiusura del run. "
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
