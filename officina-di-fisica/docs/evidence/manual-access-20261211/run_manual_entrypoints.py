"""Disposable composed-backend/browser check; never uses live accounts or data."""
import json
from pathlib import Path
import subprocess
import sys

app=Path(sys.argv[1]).resolve(); output=Path(sys.argv[2]).resolve();output.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(app))
from tests.test_manual_access import ManualAccess

fixture=ManualAccess('test_course_grant_is_specific_and_revocation_applies_on_next_read')
try:
    fixture.setUp();fixture.grant('C1')
    config={'base':fixture.base,'c1':fixture.plates['C1'],'c2':fixture.plates['C2'],
            'playwright':sys.argv[4],'output':str(output),
            'cookies':[{'name':c.name,'value':c.value,'url':fixture.base} for c in fixture.student.jar]}
    run=subprocess.run([sys.argv[3],str(Path(__file__).with_name('verify_manual_entrypoints.mjs'))],
                       input=json.dumps(config),capture_output=True,text=True,timeout=90,cwd=app)
    print(run.stdout)
    if run.stderr:print(run.stderr,file=sys.stderr)
    raise SystemExit(run.returncode)
finally:
    fixture.doCleanups()
