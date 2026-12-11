"""Use a fresh AND-291 lease once, then verify its terminal handoff."""
import copy
import datetime as dt
import json
import os
import sys
import time

from assignment_wake import has_live_runs, has_pending_wakes
from native_catalog_control import (
    AGENT, COMPANY, CONFIG, END, HERE, PROJECT, bound_run, current_agent, get_runs, now, read, req,
)
from native_catalog_probe import once, require, sha
from native_terminal_probe import DOCUMENT, ISSUE


LEASE = "cric-20261211-and291-assignment-only-v3"
BASELINE = {"nativeDocumentId": "561b6811-ff3d-4e94-8a9d-944cc941afe4",
            "nativeRevisionId": "30e6e2af-7813-470e-9ad7-22e08db80294",
            "catalogDocumentId": "ac73484d-3f89-4e96-8bc5-446f7f37860b",
            "precedingRunId": "efdcb93d-815c-43b0-b821-884e62e83e11",
            "blockedRecoveryRunId": "c4ca44b7-11a1-43f7-9202-92d096e3d46a"}
FILES = ("native_catalog_control.py", "native_catalog_probe.py", "native_handoff_probe.py",
         "native_terminal_control.py", "native_terminal_probe.py", "transport_argv.py", "assignment_wake.py")


def relevant_runs():
    return [run for run in get_runs() if bound_run(run, ISSUE)]


def wake_diagnostics():
    return req("issues/" + ISSUE + "/diagnostics/wakes")


def start():
    require(now() < END - dt.timedelta(minutes=3), "outside mission")
    require(not any((folder / "STOP").exists() for folder in (HERE, HERE.parent, HERE.parent.parent)), "STOP present")
    require(not (HERE / "handoff-intent.json").exists(), "handoff already prepared")
    path = "issues/" + ISSUE
    issue = req(path)
    agent = current_agent()
    before = {key: copy.deepcopy(agent[key]) for key in (*CONFIG, "budgetMonthlyCents", "status")}
    timer = before["runtimeConfig"]["heartbeat"]
    require(issue["identifier"] == "AND-291" and issue["status"] == "done" and issue["projectId"] == PROJECT
            and issue["assigneeAgentId"] == AGENT and issue.get("assigneeUserId") is None
            and not issue.get("checkoutRunId") and not issue.get("executionRunId"), "AND-291 is not at the expected terminal checkpoint")
    require(agent["status"] in ("idle", "error") and agent["adapterType"] == "codex_local"
            and agent["companyId"] == COMPANY and not timer["enabled"] and not timer["wakeOnDemand"]
            and timer["maxConcurrentRuns"] == 1 and not has_live_runs(get_runs())
            and not has_pending_wakes(wake_diagnostics()), "agent or wake queue is not isolated")
    require(before["adapterConfig"]["model"] == "gpt-6-luna"
            and before["adapterConfig"]["modelReasoningEffort"] == "medium", "producer configuration changed")
    prior_runs = relevant_runs()
    require(prior_runs and prior_runs[0].get("finishedAt"), "missing terminal predecessor")
    issues_before = [run["id"] for run in prior_runs]
    expires = min(now() + dt.timedelta(minutes=10), END)
    once(HERE / "handoff-intent.json", {"lease": LEASE, "before": before, "issueBefore": issue["status"],
                                       "beforeRunIds": issues_before})
    once(HERE / "handoff-contract.json", {"lease": LEASE, "issueId": ISSUE, "agentId": AGENT,
          "expiresAt": expires.isoformat(), "owner": "coordinatore di integrazione CRIC",
          "maxProviderUSD": "0", "mode": "native_terminal_handoff_assignment_only",
          "previousRunId": prior_runs[0]["id"],
          "baseline": BASELINE, "package": {name: sha(HERE / name) for name in FILES}})
    desired = {key: copy.deepcopy(before[key]) for key in CONFIG}
    desired["adapterConfig"].update(command=str(HERE / "native_terminal_probe.py"), cwd=str(HERE), timeoutSec=85)
    desired["runtimeConfig"]["heartbeat"]["wakeOnDemand"] = True
    once(HERE / "configuration-intent.json", desired)
    updated = req("agents/" + AGENT, {"adapterConfig": desired["adapterConfig"]}, "PATCH")
    require(updated["adapterConfig"] == desired["adapterConfig"]
            and updated["runtimeConfig"] == before["runtimeConfig"]
            and updated["budgetMonthlyCents"] == before["budgetMonthlyCents"], "temporary command mismatch")
    updated = req("agents/" + AGENT, {"runtimeConfig": desired["runtimeConfig"]}, "PATCH")
    require(all(updated[key] == desired[key] for key in CONFIG)
            and updated["budgetMonthlyCents"] == before["budgetMonthlyCents"], "temporary wake mismatch")
    require(req(path)["status"] == "done" and not has_pending_wakes(wake_diagnostics())
            and not has_live_runs(get_runs()), "issue or wake queue changed before assignment")
    once(HERE / "dispatch-intent.json", {"lease": LEASE, "issueId": ISSUE, "at": now().isoformat(),
                                         "source": "issue.assigned_work_invariant"})
    # This status change is the only dispatch trigger. The worker is already
    # bound, and the controller observes the scheduler without invoking it.
    assigned = req(path, {"status": "in_progress"}, "PATCH")
    require(assigned["assigneeAgentId"] == AGENT and assigned["status"] in ("in_progress", "done"),
            "assignment checkpoint mismatch")
    print(json.dumps({"issueId": ISSUE, "dispatch": "observing_native_assignment"}))


def reconcile():
    if (HERE / "coordinator-receipt.json").is_file():
        print(json.dumps(read("coordinator-receipt.json"), ensure_ascii=False))
        return
    journal = read("handoff-intent.json")
    wanted = read("configuration-intent.json")
    before = journal["before"]
    old = set(journal["beforeRunIds"])
    deadline = time.monotonic() + 85
    while True:
        runs = [r for r in relevant_runs() if r["id"] not in old]
        if (runs and not has_live_runs(get_runs()) and not has_pending_wakes(wake_diagnostics())
                and req("issues/" + ISSUE)["status"] == "done"):
            break
        if time.monotonic() >= deadline:
            raise RuntimeError("native disposition or pending wake is unresolved; keep the isolated binding")
        time.sleep(2)
    time.sleep(35)
    require(len([r for r in relevant_runs() if r["id"] not in old]) == 1
            and not has_live_runs(get_runs()) and not has_pending_wakes(wake_diagnostics())
            and req("issues/" + ISSUE)["status"] == "done",
            "wake queue changed; keep the isolated binding")
    agent = current_agent()
    require(agent["budgetMonthlyCents"] == before["budgetMonthlyCents"]
            and all(agent[key] in (before[key], wanted[key]) for key in CONFIG), "concurrent agent changes")
    if any(agent[key] != before[key] for key in CONFIG):
        req("agents/" + AGENT, {key: before[key] for key in CONFIG}, "PATCH")
    agent = current_agent()
    require(all(agent[key] == before[key] for key in (*CONFIG, "budgetMonthlyCents")), "restoration mismatch")

    receipt = read("result.json")
    require(len(runs) == 1 and runs[0]["id"] == receipt["runId"]
            and receipt["statusBeforeExit"] == "done" and receipt["artifactReadBack"]
            and receipt["providerInferenceRequests"] == 0, "native receipt mismatch")
    run = req("heartbeat-runs/" + runs[0]["id"])
    require(run["status"] == "succeeded" and run["invocationSource"] == "automation"
            and run["contextSnapshot"]["source"] == "issue.assigned_work_invariant"
            and run["usageJson"]["costUsdExact"] == "0.000000000"
            and sha(HERE / "result.json") in run["resultJson"]["summary"], "native run mismatch")
    path = "issues/" + ISSUE
    document = req(path + "/documents/" + DOCUMENT)
    require(document["id"] == receipt["documentId"] and sha(HERE / "handoff-candidate.json") in document["body"],
            "delivered document mismatch")
    issue = req(path)
    require(issue["status"] == "done" and issue["assigneeAgentId"] == AGENT, "native terminal disposition lost")
    check = [r for r in relevant_runs() if r["id"] not in old]
    require(len(check) == 1 and check[0]["id"] == run["id"], "auto-respawn detected")
    summary = {**receipt, "issue": issue["identifier"], "status": issue["status"], "finishedAt": run["finishedAt"],
               "nativeCostUsd": run["usageJson"]["costUsdExact"], "agentStatus": agent["status"],
               "agentConfigurationRestored": True, "inferenceRequests": 0, "runCountObserved": len(check),
               "nativeAccountingReceipt": run["usageJson"]["accountingReceiptId"],
               "resultSHA256": sha(HERE / "result.json"), "coordinatorReadBackVerified": True}
    once(HERE / "coordinator-receipt.json", summary)
    print(json.dumps(summary, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    os.chdir(HERE)
    if sys.argv[1:] == ["start"]:
        start()
    elif sys.argv[1:] == ["reconcile"]:
        reconcile()
    else:
        raise SystemExit("use start or reconcile")
