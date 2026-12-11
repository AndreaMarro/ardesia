from pathlib import Path
import os,sys,json,sqlite3,tempfile,hashlib,subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
STAGE=Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211/quaderni-release-416-bbcac2884df6/officina-di-fisica')
GIT=Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211/diary-next-20261211')
OUT=Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211/current-three-checks-0849/c2')
SOURCE=Path('/Users/andreamarro/Paperclip-Workspaces/ardesia-ops-20261210/lancio-20261211/quaderni-archive-prepare-0435/pdf-preservation-0449/production-after.sqlite3')
SHA='bbcac2884df669871c2f19eaed1df1f004d672d0'
OUT.mkdir(parents=True,exist_ok=True)
data=Path(tempfile.mkdtemp(prefix='cric-c2-choice-'))
for n in ('uploads','pdf'): (data/n).mkdir()
for k in list(os.environ):
    if k.startswith(('ASTRA_','CRIC_','NEON_','VERCEL_')): os.environ.pop(k)
os.environ['ASTRA_DATA']=str(data)
sys.path.insert(0,str(STAGE)); os.chdir(STAGE)
from server.adapters.migrations import migrate
before=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
with sqlite3.connect(SOURCE.as_uri()+'?mode=ro',uri=True) as src:
    heads=src.execute('SELECT id,live,draft FROM heads ORDER BY id').fetchall()
    versions=src.execute('SELECT id,v,payload FROM versions ORDER BY id,v').fetchall()
with sqlite3.connect(data/'officina.sqlite3') as db:
    db.execute('BEGIN IMMEDIATE')
    migrate(db, [p.read_text() for p in sorted((STAGE/'migrations').glob('[0-9][0-9][0-9]_*.sql'))])
    db.executemany('INSERT INTO heads VALUES(?,?,?)',heads)
    db.executemany('INSERT INTO versions VALUES(?,?,?,?,?)', [(i,v,p,'synthetic-fixture-copy',0) for i,v,p in versions])
    db.execute("INSERT INTO settings VALUES('commerce','{}')")
    assert db.execute('SELECT count(*) FROM users').fetchone()[0]==0
    assert db.execute('SELECT count(*) FROM sessions').fetchone()[0]==0
    assert db.execute('SELECT count(*) FROM attempts').fetchone()[0]==0
files=['server/application/error_diary.py','server/domain/error_diary.py','server/application/study.py','server/domain/assessment.py','static/js/diario.js','static/js/practice.js','static/js/studente.js','static/js/studente-model.js','static/js/c2-aiuti.js']
checks=[]
for f in files:
    expected=subprocess.check_output(['git','-C',str(GIT),'show',SHA+':officina-di-fisica/'+f])
    got=(STAGE/f).read_bytes()
    checks.append({'path':f,'sha256':hashlib.sha256(got).hexdigest(),'gitMatch':got==expected})
assert all(c['gitMatch'] for c in checks)
receipt={'observedAt':datetime.now(ZoneInfo('Europe/Rome')).isoformat(),'sourceCommit':SHA,'sourceArchiveSha256':before,'sourceArchiveReadMode':'ro','sourceArchiveHistoricalObservedAt':'2026-12-11T04:50:43.523963+01:00','heads':len(heads),'versions':len(versions),'copiedTables':['heads','versions.id,v,payload'],'personalTablesCopied':False,'initializeCalled':False,'provisionCalled':False,'productionWrites':False,'syntheticFixture':True,'dataPath':str(data),'runtimeFiles':checks}
(OUT/'fixture-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
from server.web import Handler,ThreadingHTTPServer
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
info={'port':server.server_port,'dataPath':str(data),'out':str(OUT),'sourceCommit':SHA}
(OUT/'server-info.json').write_text(json.dumps(info,indent=2)+'\n')
print(json.dumps(info),flush=True)
server.serve_forever()
