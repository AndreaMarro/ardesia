"""Compare Vercel's uploaded source inventory with the tracked candidate inputs."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

root, manifest, deployment, output = sys.argv[1:]
root = Path(root)
expected = json.loads(Path(manifest).read_bytes())
raw = subprocess.check_output(["vercel", "api", "/v6/deployments/" + deployment + "/files",
                               "--scope", "andreas-projects-6d4e9791"])
source = next(tree for tree in json.loads(raw) if tree["name"] == "src")

def files(tree, prefix=""):
    for entry in tree["children"]:
        name = prefix + entry["name"]
        if entry["type"] == "directory":
            yield from files(entry, name + "/")
        else:
            yield name, entry["uid"]

remote = dict(files(source))
changes = []
for name, digest in expected["files"].items():
    contents = (root / name).read_bytes()
    if hashlib.sha256(contents).hexdigest() != digest or hashlib.sha1(contents).hexdigest() != remote.get(name):
        changes.append(name)
extra = sorted(remote.keys() - expected["files"].keys())
passed = not changes and not extra
report = {"status": "PASS" if passed else "FAIL", "commit": expected["commit"], "appTree": expected["appTree"],
          "deployment": deployment, "trackedSourceFiles": len(expected["files"]), "remoteFiles": len(remote),
          "missingOrDifferent": changes, "unexpected": extra, "runtimeEditorialService": "server/editorial/service.py" in remote,
          "draftOrCorpusTools": sorted(n for n in remote if n.startswith(("editorial/", "tools/corpus_engineering/")))}
Path(output).write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report))
sys.exit(0 if passed else 1)
