import json
from server.application.error_diary import ErrorDiary

def question(id,skill,family):
    return dict(id=id,kind="question",course="C1",title=id,prompt=id,skill=skill,family=family,difficulty=1)
rows=[dict(id="C1",kind="course"),dict(id="P",kind="lesson",course="C1",title="Prerequisito"),
      dict(id="S",kind="lesson",course="C1",title="Competenza",prerequisites=["P"]),
      question("S1","S","A"),question("S2","S","B"),question("P1","P","C"),question("P2","P","D")]
index={r["id"]:r for r in rows}
def attempt(id,correct,stamp,seq):
    return dict(id=id,v=1,skill=index[id]["skill"],family=index[id]["family"],correct=correct,aided=0,stamp=stamp,seq=seq,run_course="C1",run="run-"+id,idx=0,mode="study")
class Repo:
    def __init__(self,attempts):self.attempts=attempts
    def entitled(self,user,rows,course):return course=="C1"
    def diary_attempts(self,uid):return self.attempts
    def record(self,id,v):return index[id]
    def exposures(self,uid):return set()
    def now(self):return 1101
    def run(self,id,uid):return {"items":json.dumps([{"answer":"1"}])}
cases={"review":[attempt("S1",False,1000,1),attempt("S2",True,1100,2)],
       "prerequisite":[attempt("P1",False,900,1),attempt("P2",False,901,2),attempt("S1",False,1000,3)]}
results={}
for expected,attempts in cases.items():
    for minutes in ("5","15"):
        for extended in (False,True):
            d=ErrorDiary(Repo(attempts),{"id":"synthetic"},rows,"C1")
            page=d.page({"minutes":minutes},extended)
            item=next(i for i in page["items"] if i["run"]=="run-S1")
            assert item["next"]["step"]==expected,item["next"]
            results[f"{expected}/{minutes}/v{2 if extended else 1}"]=page
print(json.dumps(results,ensure_ascii=False,sort_keys=True,indent=2))
