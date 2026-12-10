"""Use the unmodified independent comparators on verified current and historical observations.
Not the frozen report()/registry gate: diagnostic scientific/code checks only.
"""
import json,sys,hashlib,importlib,zipfile,tempfile,shutil,os,subprocess
from pathlib import Path
import collect as c
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]; REPO=ROOT/'product'
PREFIX="tools/corpus_engineering/"
MODS=["experiments_C2_code_partial_review","experiments_flow_continuity_code_verifier",
      "experiments_C2_flows_interfaces_code_verifier","experiments_hydraulics_buoyancy_code_verifier",
      *[f"experiments_C{n}_code_partial_verifier" for n in range(3,7)]]
PRIMARY=["editorial/reviews/experiments-C2-hydraulics-continuity-prompt-primary-20261125.json",
         "editorial/reviews/experiments-C2-flow-capillarity-prompt-primary-20261125.json",
         *[f"editorial/reviews/C{n}-{count}-source-only-primary-20261125.json" for n,count in [(3,36),(4,29),(5,27),(6,6)]]]
def check(ok,reason):
    if not ok: raise ValueError(reason)
def exact_checks_ok(rows):
    return bool(rows) and all(x.get("ok") is True for x in rows)
def convert(course,group,mods,proof,sources):
    if course=="C2":
        if group=="hydraulics-buoyancy":
            m=mods["experiments_hydraulics_buoyancy_code_verifier"]
            checks=m.exact_checks(); values=m.compare_installed(proof)
            return {k:dict(id=k,mathTasksClocksOk=exact_checks_ok(checks[k]) and v["ok"],
                           codeGeometryOk=None,manualityFailure=None,details=v,
                           independentExactOk=exact_checks_ok(checks[k])) for k,v in values.items()}
        boundary=mods["experiments_C2_code_partial_review"]
        m=mods["experiments_flow_continuity_code_verifier"] if group=="flow-continuity" else mods["experiments_C2_flows_interfaces_code_verifier"].for_group(group)
        checks=m.exact_checks(); values=boundary.compare(m,proof,sources)
        return {k:dict(id=k,mathTasksClocksOk=exact_checks_ok(checks[k]) and v["installedScalarTasksAndClocksOk"],
                       codeGeometryOk=v["geometryCodeOk"],manualityFailure=None,details=v,
                       independentExactOk=exact_checks_ok(checks[k])) for k,v in values.items()}
    m=mods[f"experiments_{course}_code_partial_verifier"]
    return {r["id"]:dict(id=r["id"],mathTasksClocksOk=r["sourceMathAndActualTasksOk"],
                        codeGeometryOk=r["consumerCodeGeometryOk"],manualityFailure=r["ManualityFailure"],
                        manualSupportGap=r.get("ManualSupportGap"),details=r) for r in m.compare(group,proof,sources)}
def flags(row):
    return {k:v for k,v in row.items() if k not in ("id","details")}
def run():
    check(shutil.disk_usage(ROOT).free>=600*1024**2,"Low disk; no comparison")
    check(not any((p/"STOP").exists() for p in (ROOT,ROOT/"officina",ROOT/"rilascio",HERE)),"STOP")
    check(not (HERE/"comparison-verified.json").exists(),"Comparison already recorded")
    summary=json.loads((HERE/"summary-verified.json").read_text())
    check(c.sha((HERE/"observations.zip").read_bytes())==summary["artifactSha256"],"Artifact digest")
    check(summary["candidateBase"]==c.BASE and summary["runtime"]==c.RUNTIME and summary["collectionComplete"],"Collection identity")
    result={"base":c.BASE,"runtime":c.RUNTIME,"historicalRuntime":c.HISTORICAL,"runId":summary["runId"],
            "artifactSha256":summary["artifactSha256"],"scope":"ORIGINAL_COMPARATOR_DIAGNOSTIC_ONLY",
            "groups":[],"activityCredit":0,"overallComplete":False,"humanApproval":"NOT_RUN","publicationAction":"NONE"}
    with tempfile.TemporaryDirectory(prefix="cric-compare-") as tmp, zipfile.ZipFile(HERE/"observations.zip") as z:
        app=Path(tmp)/"app"; dependencies={}
        for name in [PREFIX+x+".py" for x in MODS]+PRIMARY:
            data=c.blob(REPO,c.BASE,c.APP+"/"+name); p=app/name
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open("xb") as f:f.write(data)
            dependencies[name]=c.sha(data)
        sys.path.insert(0,str(app))
        mods={x:importlib.import_module("tools.corpus_engineering."+x) for x in MODS}
        for name,m in mods.items():
            check(Path(m.__file__).resolve()==(app/(PREFIX+name+".py")).resolve(),"Wrong comparator module")
            check(c.sha(Path(m.__file__).read_bytes())==dependencies[PREFIX+name+".py"],"Comparator pin differs")
            if hasattr(m,"PRIMARY"):
                check(c.sha((app/m.PRIMARY).read_bytes())==m.PRIMARY_SHA,"Primary differs")
            if hasattr(m,"PRIMARY_PATH"):
                check(c.sha((app/m.PRIMARY_PATH).read_bytes())==m.PRIMARY_SHA256,"Primary differs")
        result["dependencies"]=dependencies
        seen=set()
        for rec in summary["groups"]:
            course,group=rec["course"],rec["group"];label=course+"-"+group
            old,sources,_,protocol,oldsha=c.baseline(REPO,course,group)
            raw=z.read(label+".raw.json");check(c.sha(raw)==rec["rawSha256"] and oldsha==rec["historicalReportSha256"],"Evidence digest differs")
            metrics=c.validate(raw,old,sources,course,group,protocol)
            check(metrics["records"]==rec["records"],"Record count")
            a=convert(course,group,mods,old,sources); b=convert(course,group,mods,c.parse(raw),sources)
            check(set(a)==set(b)==set(rec["sourceIds"]) and not (seen&set(b)),"Comparator identity")
            seen.update(b)
            changes={k:{"historical":flags(a[k]),"current":flags(b[k])}for k in b if flags(a[k])!=flags(b[k])}
            def negatives(rows):
                return [k for k,r in rows.items() if r["mathTasksClocksOk"] is not True
                        or r["codeGeometryOk"] is False or r["manualityFailure"] is True or r.get("manualSupportGap") is True]
            oldneg=negatives(a);newneg=negatives(b)
            result["groups"].append(dict(course=course,group=group,rawSha256=rec["rawSha256"],count=len(b),
                                         oldNegativeIds=oldneg,currentNegativeIds=newneg,
                                         newlyNegativeIds=sorted(set(newneg)-set(oldneg)),
                                         noLongerNegativeIds=sorted(set(oldneg)-set(newneg)),
                                         flagChanges=changes,records=[dict(historical=a[k],current=b[k]) for k in sorted(b)]))
            print(label,len(b),"old negatives",len(oldneg),"current negatives",len(newneg),"flag changes",len(changes),flush=True)
        check(len(seen)==129 and len(result["groups"])==20,"Coverage incomplete")
        for path,sha in dependencies.items():check(c.sha((app/path).read_bytes())==sha,"Comparator dependency changed")
    result.update(recordCount=len(seen),groupCount=len(result["groups"]))
    p=HERE/"comparison-verified.json"
    with p.open("x")as f:json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False)
    print("TOTAL",result["recordCount"],"records;",sum(len(g["currentNegativeIds"])for g in result["groups"]),"partial negative IDs;",sum(len(g["newlyNegativeIds"])for g in result["groups"]),"new negative;",sum(len(g["noLongerNegativeIds"])for g in result["groups"]),"no longer negative; no credit",flush=True)
if __name__=="__main__":run()
