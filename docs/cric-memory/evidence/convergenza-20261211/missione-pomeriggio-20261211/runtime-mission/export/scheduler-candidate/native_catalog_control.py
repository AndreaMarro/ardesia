"""Prepare, dispatch once, reconcile terminal run and restore one native agent."""
import copy
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import urllib.request
from zoneinfo import ZoneInfo

from native_catalog_probe import once, require, sha


HERE = Path(__file__).resolve().parent
COMPANY = "f481b77b-34ab-40a9-8e1d-5d7456b74dbd"
PROJECT = "090d98eb-333b-4bba-8c95-236e8fd27dae"
AGENT = "cd239dc3-848b-4cb7-98ee-57bb96c695cb"
SERVER = "http://127.0.0.1:3100"
CAMPAIGN = "AND-273"
TITLE = "CRIC 11 dic · Preflight nativo del catalogo API e della patch cache-write"
LEASE = "cric-20261211-native-catalog-and-cache-pins-v1"
FILES = ("native_catalog_probe.py", "native_catalog_control.py", "transport_argv.py",
         "file-pins.json", "paperclip-upstream.patch", "harness-cache-write.patch")
END = dt.datetime(2026, 12, 12, tzinfo=ZoneInfo("Europe/Rome"))
CONFIG = ("adapterConfig", "runtimeConfig")


def req(path, payload=None, method="GET"):
    data = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(SERVER + "/api/" + path, data=data, method=method,
                                     headers={"Accept": "application/json", "Content-Type": "application/json",
                                              "Origin": SERVER})
    with urllib.request.urlopen(request, timeout=9) as response:
        return json.load(response)


def current_agent():
    return req("agents/" + AGENT)


def get_runs():
    return req("companies/" + COMPANY + "/heartbeat-runs?agentId=" + AGENT + "&limit=100&summary=true")


def active(run):
    return run["status"] in ("queued", "running")


def bound_run(run, issue_id):
    return issue_id in (run.get("issueId"), (run.get("contextSnapshot") or {}).get("issueId"))


def read(name):
    return json.loads((HERE / name).read_bytes())


def now():
    return dt.datetime.now(ZoneInfo("Europe/Rome"))


def prepare_and_start():
    require(now() < END - dt.timedelta(minutes=3), "outside mission")
    require(not Path("dispatch-intent.json").exists(), "dispatch already journaled")
    require(not any((folder / "STOP").exists() for folder in (HERE, HERE.parent, HERE.parent.parent)), "STOP present")
    agent = current_agent()
    before = {key: copy.deepcopy(agent[key]) for key in (*CONFIG, "budgetMonthlyCents")}
    timer = before["runtimeConfig"]["heartbeat"]
    require(agent["status"] == "idle" and agent["adapterType"] == "codex_local"
            and agent["companyId"] == COMPANY and not timer["enabled"] and not timer["wakeOnDemand"]
            and timer["maxConcurrentRuns"] == 1 and not any(map(active, get_runs())), "agent is not idle or isolated")
    require(before["adapterConfig"]["model"] == "gpt-6-luna"
            and before["adapterConfig"]["modelReasoningEffort"] == "medium", "producer configuration changed")

    parent = req("issues/" + CAMPAIGN)
    require(parent["projectId"] == PROJECT and parent["companyId"] == COMPANY, "unexpected campaign")
    issues = req("companies/" + COMPANY + "/issues")
    require(not any(i["title"] == TITLE for i in issues), "existing pilot; reconcile")
    package = {filename: sha(HERE / filename) for filename in FILES}
    expires = min(now() + dt.timedelta(minutes=8), END)
    description = (
        f"Campagna {CAMPAIGN} · contratto {LEASE} · scadenza {expires.isoformat()}.\n\n"
        "Proprietario: CRIC V2 · Luna · memoria e handoff. Adattatore codex_local con trasporto "
        "gpt-6-luna/medium e comando deterministico fissato dal pacchetto. Nessuna inferenza. "
        "Limite di spesa: 0 USD. Una GET al catalogo OpenAI con il binding già gestito da Paperclip. "
        "Strumenti: trasporto HTTPS a host fissato, letture native in loopback, SHA256 locale.\n\n"
        "Dipendenze: server 2026.1207.0 al commit 89c6e38ad182962d6deb99f58580b822131316f2; "
        "runner e patch fissati in contract.json. Unico ambito scrivibile: la cartella privata del pilot "
        "e la ricevuta di questo incarico. Nessun aggiornamento del prodotto, del runtime installato "
        "o delle tariffe.\n\n"
        "Consegna: corrispondenza dei file installati con la baseline, esito di catalogo per i quattro "
        "modelli e prova nativa con zero inferenze. Il coordinatore verifica l'artefatto per digest, "
        "riacquisisce lo stato finale del run e ripristina la configurazione originale. "
        "Il saldo promozionale e l'esecuzione dei modelli richiedono evidenze proprie."
    )
    once(HERE / "preparation-intent.json", {"lease": LEASE, "package": package, "before": before})
    issue = req("companies/" + COMPANY + "/issues",
                {"projectId": PROJECT, "parentId": parent["id"], "title": TITLE, "description": description,
                 "status": "in_progress", "scope": "board", "priority": "medium", "assigneeAgentId": AGENT}, "POST")
    once(HERE / "created.json", {"id": issue["id"], "identifier": issue["identifier"]})
    require(issue["parentId"] == parent["id"] and issue["assigneeAgentId"] == AGENT, "issue binding mismatch")

    modules = Path.home() / ".npm/_npx/43414d9b790239bb/node_modules/@paperclipai"
    prior = HERE.parent / "harness-v2/handoff-model-v4-20261211"
    pins = []
    for row in read("file-pins.json")["changedFiles"]:
        prefix, name = row["file"].split("/", 1)
        if prefix == "harness":
            source = prior / name
        elif prefix in ("adapter-utils", "adapter-codex-local"):
            source = modules / row["file"]
        else:
            continue
        pins.append({**row, "path": str(source)})
    once(HERE / "contract.json", {"expiresAt": expires.isoformat(), "agentId": AGENT,
                                 "issueId": issue["id"], "installedPins": pins, "package": package})
    desired = {key: copy.deepcopy(before[key]) for key in CONFIG}
    desired["adapterConfig"].update(command=str(HERE / "native_catalog_probe.py"), cwd=str(HERE), timeoutSec=65)
    desired["runtimeConfig"]["heartbeat"]["wakeOnDemand"] = True
    once(HERE / "configuration-intent.json", desired)
    updated = req("agents/" + AGENT, {"adapterConfig": desired["adapterConfig"]}, "PATCH")
    require(updated["adapterConfig"] == desired["adapterConfig"] and updated["runtimeConfig"] == before["runtimeConfig"]
            and updated["budgetMonthlyCents"] == before["budgetMonthlyCents"], "temporary command mismatch")
    updated = req("agents/" + AGENT, {"runtimeConfig": desired["runtimeConfig"]}, "PATCH")
    require(all(updated[key] == desired[key] for key in CONFIG)
            and updated["budgetMonthlyCents"] == before["budgetMonthlyCents"], "temporary wake mismatch")
    require(not any(active(r) or bound_run(r, issue["id"]) for r in get_runs()), "native run already emerged")
    once(HERE / "dispatch-intent.json", {"lease": LEASE, "issueId": issue["id"], "at": now().isoformat()})
    reply = req("agents/" + AGENT + "/heartbeat/invoke",
                {"forceFreshSession": True, "reason": "Preflight nativo del catalogo API e dei pin cache-write",
                 "triggerDetail": "manual", "idempotencyKey": LEASE, "payload": {"issueId": issue["id"]}}, "POST")
    once(HERE / "invoke.json", {k: reply.get(k) for k in ("id", "runId", "status", "issueId")})
    print(json.dumps({"issue": issue["identifier"], "invoke": read("invoke.json")}), flush=True)


def reconcile():
    issue = read("created.json")
    wanted = read("configuration-intent.json")
    before = read("preparation-intent.json")["before"]
    deadline = time.monotonic() + 85
    while True:
        runs = [r for r in get_runs() if bound_run(r, issue["id"])]
        if runs and not any(map(active, runs)):
            break
        if time.monotonic() >= deadline:
            require(not any(map(active, get_runs())), "execution still active; reconcile separately")
            break
        time.sleep(2)
    agent = current_agent()
    require(not any(map(active, get_runs())), "agent still executing; reconcile separately")
    require(agent["budgetMonthlyCents"] == before["budgetMonthlyCents"]
            and all(agent[key] in (before[key], wanted[key]) for key in CONFIG),
            "concurrent agent changes; manual reconciliation")
    if any(agent[key] != before[key] for key in CONFIG):
        req("agents/" + AGENT, {key: before[key] for key in CONFIG}, "PATCH")
    agent = current_agent()
    require(all(agent[key] == before[key] for key in (*CONFIG, "budgetMonthlyCents")), "restoration mismatch")
    require(len(runs) == 1, "expected exactly one native run")
    run = req("heartbeat-runs/" + runs[0]["id"])
    result = read("result.json")
    require(run["status"] == "succeeded" and result["runId"] == run["id"]
            and result["issueId"] == issue["id"] and result["contractSHA256"] == sha(HERE / "contract.json")
            and result["providerInferenceRequests"] == 0, "native receipt mismatch")
    body = ("# Preflight Paperclip · catalogo API e patch cache-write\n\n"
            "Esecuzione deterministica con zero richieste di inferenza. "
            "La disponibilità nel catalogo va distinta da un risultato di inferenza con effort specifico. "
            "La fatturazione e il saldo del credito si verificano nella pagina Billing dell'organizzazione.\n\n"
            f"Ricevuta SHA256 `{sha(HERE / 'result.json')}`.\n\n```json\n"
            + json.dumps(result, indent=2, ensure_ascii=False) + "\n```\n")
    path = "issues/" + issue["id"]
    document = req(path + "/documents/runtime-preflight",
                   {"title": "Ricevuta nativa", "format": "markdown", "body": body,
                    "changeSummary": "Singolo preflight deterministico", "baseRevisionId": None}, "PUT")
    require(req(path + "/documents/runtime-preflight")["body"] == body, "receipt delivery read-back mismatch")
    target_status = "done" if result["providerMetadataHttpStatus"] == 200 and all(
        row["matchesBaseline"] for row in result["installedFiles"]) else "in_review"
    updated = req(path, {"status": target_status}, "PATCH")
    require(updated["status"] == target_status, "issue disposition mismatch")
    receipt = {"issue": issue, "run": {k: run.get(k) for k in ("id", "status", "startedAt", "finishedAt",
                                                              "errorCode", "usageJson", "usageResultJson")},
               "document": document.get("id"), "issueStatus": target_status,
               "restorationVerified": True, "resultSHA256": sha(HERE / "result.json"), "result": result}
    once(HERE / "coordinator-receipt.json", receipt)
    print(json.dumps(receipt, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    os.chdir(HERE)
    if sys.argv[1:] == ["start"]:
        prepare_and_start()
    elif sys.argv[1:] == ["reconcile"]:
        reconcile()
    else:
        raise SystemExit("use start or reconcile")
