"""Verifica su GitHub i run push registrati per il merge del prodotto e conserva gli esiti terminali."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import time

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("registration", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--attendi", type=int, default=0, metavar="MINUTI")
args = parser.parse_args()
receipt = json.loads(args.registration.read_text())
repository = "AndreaMarro/ardesia"
required = {"Officina di Fisica", "Cric corpus engineering"}


def api(path):
    command = ["gh", "api", f"repos/{repository}/actions/runs/{path}"]
    for attempt in range(3):
        try:
            return json.loads(subprocess.check_output(command))
        except subprocess.CalledProcessError:
            if attempt == 2:
                raise
            time.sleep(8)


def check_run(record):
    identifier = record["databaseId"]
    run = api(str(identifier))
    if (run["event"], run["head_sha"], run["head_branch"], run["name"]) != (
        "push", receipt["sha"], "officina-di-fisica", record["name"]
    ):
        raise ValueError(f"{identifier} appartiene a un altro evento, ramo o prodotto")
    confirmed = {
        "databaseId": identifier, "name": run["name"], "url": run["html_url"], "event": run["event"],
        "sha": run["head_sha"], "attempt": run["run_attempt"], "status": run["status"], "conclusion": run["conclusion"]
    }
    if run["status"] == "completed":
        jobs = api(f"{identifier}/attempts/{run['run_attempt']}/jobs?per_page=100")
        assert jobs["total_count"] == len(jobs["jobs"]) > 0
        confirmed["jobs"] = [{"name": j["name"], "conclusion": j["conclusion"], "url": j["html_url"]}
                             for j in jobs["jobs"]]
    return confirmed


records = receipt["workflows"]
assert {r["name"] for r in records} >= required
deadline = time.monotonic() + args.attendi * 60
previous = None
while True:
    runs = [check_run(r) for r in records]
    statuses = [(r["name"], r["status"], r["conclusion"]) for r in runs]
    if statuses != previous:
        print(statuses, flush=True)
        previous = statuses
    if all(r["status"] == "completed" for r in runs):
        break
    if time.monotonic() >= deadline:
        raise SystemExit("I workflow del push prodotto sono ancora in corso.")
    time.sleep(min(45, max(1, deadline - time.monotonic())))

result = {"utc": datetime.now(timezone.utc).isoformat(), "repository": repository, "sha": receipt["sha"], "workflows": runs}
args.output.parent.mkdir(exist_ok=True, parents=True)
args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
for run in runs:
    if run["conclusion"] != "success" or any(j["conclusion"] != "success" for j in run["jobs"]):
        raise SystemExit(f"Gate del prodotto da esaminare: {run['url']}")
print(f"{sum(len(r['jobs']) for r in runs)} job riusciti su {receipt['sha']}")
