"""Diagnostic observations only. Never transfers registry or publication credit."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

BASE = "1351da1aab8c2a557db37dcc406c89f52f7bf475"
RUNTIME = "6c14b612b2af801ea070dbbc55eae314d0671676052583ece84a018074461abf"
HISTORICAL = "1a3502eb7459884e9278fd10c11211d5dfae3fa89c4fe489e4c3d116c72a8bba"
SOURCE = "5d1dc8dc7b601aef959d10d564c75462be74708d"
GROUPS = {"C2": ("hydraulics-buoyancy","flow-continuity","bernoulli","viscosity-poiseuille","networks","capillarity"),
          "C3": ("state","calorimetry","first-law","paths","entropy"),
          "C4": ("electrostatics","materials-current","capacitors","magnetism"),
          "C5": ("oscillation-waves","energy-sound","fields-photons","nuclear-optics"),
          "C6": ("cross-domain",)}
COUNTS = {"C2":31,"C3":36,"C4":29,"C5":27,"C6":6}
SOURCE_COUNTS = {**COUNTS, "C2":41}
WRAPPER = {"collectorWrapperSha256","runtimeProfileBefore","runtimeProfileAfter","terminalStatus","resourceGuard"}
MIN_FREE = 2*1024**3
APP = "officina-di-fisica"

def sha(raw): return hashlib.sha256(raw).hexdigest()
def require(ok, message):
    if not ok: raise ValueError(message)
def encode(value):
    return (json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def same_json(a,b):
    # JavaScript JSON.stringify normalizes integral doubles (e.g. 8.0 -> 8).
    # No boolean/numeric coercion, no tolerance for changed numeric values.
    if type(a) in (int,float) and type(b) in (int,float):
        return math.isfinite(a) and math.isfinite(b) and a==b
    if type(a) is not type(b): return False
    if isinstance(a,dict): return a.keys()==b.keys() and all(same_json(a[k],b[k]) for k in a)
    if isinstance(a,list): return len(a)==len(b) and all(same_json(x,y) for x,y in zip(a,b))
    return a==b

def pairs(rows):
    out={}
    for k,v in rows:
        require(k not in out,"Duplicate JSON key")
        out[k]=v
    return out
def parse(raw):
    def bad(v): raise ValueError("Nonfinite JSON token: "+v)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)
def env():
    return {"PATH":os.environ.get("PATH",os.defpath),"LANG":"C","TZ":"UTC",
            "GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":os.devnull,
            "GIT_NO_REPLACE_OBJECTS":"1","GIT_TERMINAL_PROMPT":"0",
            "GIT_OPTIONAL_LOCKS":"0","PYTHONDONTWRITEBYTECODE":"1"}
def cmd(repo,*args):
    return subprocess.run(args,cwd=repo,env=env(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=45,check=True).stdout
def blob(repo,ref,path): return cmd(repo,"git","show",ref+":"+path)
def disk(*paths):
    for p in paths: require(shutil.disk_usage(p).free>=MIN_FREE,"FAIL_CLOSED free<2GiB")
def put(path,raw):
    with path.open("xb") as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())

def baseline(repo,c,g):
    require(c in GROUPS and g in GROUPS[c],"Unknown course/group")
    special=(c,g)==("C2","hydraulics-buoyancy")
    path=f"{APP}/tests/corpus/collect-C2-hydraulics-buoyancy-code-only.mjs" if special else f"{APP}/tests/corpus/collect-{c}-bounded-code-only.mjs"
    protocol=blob(repo,BASE,path)
    archived=blob(repo,BASE,f"{APP}/editorial/reviews/"+("experiments-C2-hydraulics-buoyancy-installed-code-1a35-20261125.json" if special else f"{c}-{g}-installed-code-1a35-20261125.json"))
    old=parse(archived)
    source_path=f"{APP}/content/esperienze-{c}.json"
    raw=blob(repo,SOURCE,source_path); rows=parse(raw)
    sources={r["id"]:r for r in rows}
    require(len(sources)==len(rows)==SOURCE_COUNTS[c],"Pinned source identity/count differs")
    require(old["sourceRef"]==SOURCE and old["sourcePath"]==source_path
            and old["sourceFileSha256"]==sha(raw) and old["protocolSha256"]==sha(protocol)
            and (("group" not in old) if special else old.get("group")==g) and old["runtimeProfileBefore"]==HISTORICAL
            and old["runtimeProfileAfter"]==HISTORICAL
            and old["terminalStatus"]=="COMPLETED_CODE_COLLECTION_ONLY","Historical provenance differs")
    return old,sources,path,sha(protocol),sha(archived)

def validate(raw,old,sources,c,g,protocol_sha):
    require(len(raw)<=32*1024**2,"Unbounded raw report")
    r=parse(raw)
    # Node emits phase, never the wrapper terminal status. Completion requires
    # successful process exit, both runtime checks, and this payload contract.
    require(isinstance(r,dict) and set(r)==set(old)-WRAPPER,"Raw Node contract differs")
    expected_fields={"phase":"INSTALLED_CODE_COLLECTION_ONLY_NOT_UI",
                "sourceRef":SOURCE,"sourcePath":f"{APP}/content/esperienze-{c}.json",
                "sourceFileSha256":old["sourceFileSha256"],"protocolSha256":protocol_sha,
                "UI":"NOT_RUN","scientificApproval":False,"humanApproval":"NOT_RUN",
                "publicationAction":"NONE"}
    special=(c,g)==("C2","hydraulics-buoyancy")
    if not special: expected_fields["group"]=g
    for k,v in expected_fields.items():
        require(type(r.get(k)) is type(v) and r[k]==v,"Invalid raw protocol field: "+k)
    ids=r["sourceIds"]
    require(isinstance(ids,list) and all(type(x) is str for x in ids)
            and ids==old["sourceIds"] and len(set(ids))==len(ids)
            and set(ids)<=set(sources),"Group identity changed")
    if "numericParserProbes" in old:
        require(encode(r["numericParserProbes"])==encode(old["numericParserProbes"]),
                "Numeric parser probe literals/values changed")
    records=r["records"]
    require(isinstance(records,list) and all(isinstance(x,dict) for x in records)
            and len(records)==len(ids) and {x.get("id") for x in records}==set(ids),
            "Missing, duplicate or foreign records")
    previous={x["id"]:x for x in old["records"]}
    changed={}; states=frames=prior_frames=0
    for row in records:
        key=row["id"]; orig=previous[key]
        require(type(row.get("sourceVersion")) is int and row["sourceVersion"]==sources[key]["version"],
                "Source version differs: "+key)
        if "sourceRecord" in orig:
            require(same_json(row.get("sourceRecord"),sources[key]) and same_json(row.get("sourceRecord"),orig["sourceRecord"]),"Source record differs: "+key)
        cases=row.get("cases")
        require(isinstance(cases,list) and len(cases)==len(orig["cases"]) and len(cases)>0,
                "Control-grid count changed: "+key)
        for actual,prior in zip(cases,orig["cases"]):
            x=actual.get("x")
            require(type(x) in (int,float) and math.isfinite(x) and x==prior["x"],
                    "Control-grid coordinate changed: "+key)
            if special:
                require("clockSamples" not in actual and "clockSamples" not in prior,
                        "Unexpected clock data in hydraulics-only protocol: "+key)
            else:
                require(isinstance(actual.get("clockSamples"),list),"Clock observation missing: "+key)
                frames+=len(actual["clockSamples"]); prior_frames+=len(prior["clockSamples"])
        states+=len(cases)
        fields=sorted(k for k in set(row)|set(orig)
                      if k not in row or k not in orig or encode(row[k])!=encode(orig[k]))
        if fields: changed[key]=fields
    return {"records":len(records),"states":states,"clockFrames":frames,
            "historicalClockFrames":prior_frames,"changedRecordFields":changed,"sourceIds":ids}

def run(repo,out):
    repo=repo.resolve(strict=True); app=repo/APP; out=out.resolve()
    require(not out.exists() and repo not in out.parents and out!=repo,"Use a new external output directory")
    disk(repo,out.parent)
    head=cmd(repo,"git","rev-parse","HEAD").decode().strip()
    require(cmd(repo,"git","rev-parse","HEAD^").decode().strip()==BASE,"Wrong parent candidate")
    changes=set(cmd(repo,"git","diff","--name-only",BASE,head).decode().splitlines())
    require(changes=={".github/workflows/cric-and219-current-collection.yml",
                      ".github/cric-and219-collection/collect.py",
                      ".github/cric-and219-collection/test_collect.py"},"Diagnostic tree not isolated")
    def clean():
        require(not cmd(repo,"git","status","--porcelain","--untracked-files=no","--",APP),
                "Tracked application changed")
        require(not cmd(repo,"git","diff","--name-only",BASE,"HEAD","--",APP),"Candidate tree changed")
    clean()
    fp="tools/corpus_engineering/runtime_fingerprint.py"
    require((app/fp).read_bytes()==blob(repo,BASE,APP+"/"+fp),"Runtime fingerprint code changed")
    sys.path.insert(0,str(app))
    from tools.corpus_engineering.runtime_fingerprint import runtime_fingerprint
    expected=runtime_fingerprint(app)
    require(expected["sha256"]==RUNTIME,"Unknown current runtime")
    node=shutil.which("node"); require(node is not None,"Node missing")
    out.mkdir(mode=0o700)
    summary={"schema":"cric.current-collection-summary/v1","candidateBase":BASE,
             "diagnosticCommit":head,"runtime":RUNTIME,"historicalRuntime":HISTORICAL,
             "scope":"CODE_OBSERVATIONS_ONLY","groups":[],"humanApproval":"NOT_RUN",
             "scientificApproval":False,"overallComplete":False,"activityCredit":0,"publicationAction":"NONE"}
    seen={c:set() for c in GROUPS}
    for c,groups in GROUPS.items():
        for g in groups:
            label=c+"-"+g; entry={"course":c,"group":g,"terminalStatus":"FAILED_COLLECTION"}
            try:
                disk(repo,out); clean()
                old,sources,path,protocol_sha,old_sha=baseline(repo,c,g)
                protocol=repo/path
                require(protocol.is_file() and not protocol.is_symlink() and protocol.resolve()==protocol,
                        "Protocol not a trusted file")
                require(sha(protocol.read_bytes())==protocol_sha,"Protocol differs from Git bytes")
                before=runtime_fingerprint(app); require(before==expected,"Runtime changed before collection")
                argv=[node,str(protocol)]+([] if (c,g)==("C2","hydraulics-buoyancy") else [g])
                result=subprocess.run(argv,cwd=app,env=env(),stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE,timeout=45,check=False)
                after=runtime_fingerprint(app); clean()
                require(sha(protocol.read_bytes())==protocol_sha,"Protocol changed during collection")
                require(after==before==expected,"Runtime changed during collection")
                disk(repo,out); require(len(result.stdout)<=32*1024**2,"Unbounded raw output")
                put(out/(label+".raw.json"),result.stdout)
                entry.update(rawSha256=sha(result.stdout),nodeExitCode=result.returncode)
                require(result.returncode==0,"Node protocol returned nonzero")
                metrics=validate(result.stdout,old,sources,c,g,protocol_sha)
                ids=set(metrics["sourceIds"]); require(not seen[c]&ids,"Repeated group identity")
                seen[c].update(ids)
                entry.update(metrics,terminalStatus="COMPLETED_CODE_COLLECTION_ONLY",
                             historicalReportSha256=old_sha,protocolSha256=protocol_sha,
                             runtimeProfileBefore=before["sha256"],runtimeProfileAfter=after["sha256"],
                             UI="NOT_RUN",scientificApproval=False,humanApproval="NOT_RUN",
                             activityCredit=0,publicationAction="NONE")
            except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as e:
                entry["failure"]=str(e)[:300]
            disk(repo,out); put(out/(label+".receipt.json"),encode(entry))
            summary["groups"].append(entry)
            print(label,entry["terminalStatus"],entry.get("records",0),flush=True)
    complete=all(x["terminalStatus"]=="COMPLETED_CODE_COLLECTION_ONLY" for x in summary["groups"]) and all(len(seen[c])==COUNTS[c] for c in GROUPS)
    summary.update(collectionComplete=complete,observedRecords=sum(len(x) for x in seen.values()),
                   intendedRecordCount=sum(COUNTS.values()),sourceFileRecordCount=sum(SOURCE_COUNTS.values()),
                   runnerSha256=sha(Path(__file__).read_bytes()))
    put(out/"summary.json",encode(summary))
    print("Observed",summary["observedRecords"],"of",sum(COUNTS.values()),"collection complete",complete,flush=True)
    return 0 if complete else 1

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--repo",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True); a=p.parse_args()
    sys.exit(run(a.repo,a.out))
