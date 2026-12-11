"""Dated successor verification; reuses the 02:32 native counterproof and the real consumer."""
import copy
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from zoneinfo import ZoneInfo

app=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(app))
from tests.test_manual_access import ManualAccess

fixture=ManualAccess('test_course_grant_is_specific_and_revocation_applies_on_next_read')
observations=[]
try:
    fixture.setUp();fixture.grant('C1');student=fixture.student
    origin=student.fetch('/api/runs',{'course':'C1','mode':'retest','item':'C1-Q027','requestId':'diary-audit-initial'})['id']
    student.fetch('/api/run/'+origin,{'action':'answer','idx':0,'value':'-987654321'})
    initial=student.fetch('/api/v2/courses/C1/error-diary')['items'][0]
    assert initial['assisted'] is False and initial['hints']==0
    observations.append({'case':'native_wrong_without_registered_support','assisted':initial['assisted'],'hints':initial['hints'],'atType':type(initial['at']).__name__})

    hinted=student.fetch('/api/runs',{'course':'C1','mode':'retest','item':'C1-Q034','requestId':'diary-audit-hinted'})['id']
    student.fetch('/api/run/'+hinted,{'action':'hint','idx':0})
    student.fetch('/api/run/'+hinted,{'action':'answer','idx':0,'value':'-987654321','aided':False,'assisted':False,'stamp':'invalid','at':None})
    hinted_entry=next(e for e in student.fetch('/api/v2/courses/C1/error-diary')['items'] if e['run']==hinted)
    assert hinted_entry['assisted'] is True and hinted_entry['hints']>0
    assert type(hinted_entry['at']) is int
    observations.append({'case':'native_hint_then_false_client_claim_and_invalid_stamp','assisted':hinted_entry['assisted'],'hints':hinted_entry['hints'],'atType':type(hinted_entry['at']).__name__,'meaning':'server retained support and generated its own timestamp'})

    repeat=student.fetch('/api/runs',{'course':'C1','mode':'retest','item':'C1-Q027','requestId':'diary-audit-after-solution'})['id']
    student.fetch('/api/run/'+repeat,{'action':'answer','idx':0,'value':'-987654321'})
    repeated=next(e for e in student.fetch('/api/v2/courses/C1/error-diary')['items'] if e['run']==repeat)
    assert repeated['assisted'] is True
    observations.append({'case':'new_attempt_after_same_question_feedback','assisted':repeated['assisted'],'hints':repeated['hints'],'meaning':'prior exposure remains assistance even without a new hint'})

    versions={v:student.fetch('/api/'+v+'/courses/C1/error-diary') for v in ['v1','v2']}
    for version,payload in versions.items():
        for item in payload['items']:
            assert type(item['assisted']) is bool
            for key in ['transferAt','reviewedAt','delayedAt']:
                assert key in item['observed'] and (item['observed'][key] is None or type(item['observed'][key]) is int)
            assert type(item['observed']['due']) is int
            assert ('assistedCorrectAt' in item['observed']) == (version=='v2')
    observations.append({'case':'native_v1_v2_required_fields','itemsPerVersion':{v:len(p['items']) for v,p in versions.items()},'assistedAlwaysBoolean':True,'timestampsAlwaysIntOrNull':True,'assistedCorrectAt':'v2 only'})

    for who,client in [('guest',fixture.guest),('owner',student)]:
        for version in ['v1','v2']:
            for course in ['C1','C2','C9']:
                expected=401 if who=='guest' else 200 if course=='C1' else 403
                data=client.fetch('/api/'+version+'/courses/'+course+'/error-diary',expected=expected)
                observations.append({'case':'native_course_access','actor':who,'version':version,'course':course,'status':expected,'publicMessage':data.get('error')})

    body={'run':origin,'index':0,'requestId':'diary-audit-retry'}
    retry=student.fetch('/api/v1/courses/C1/error-diary/retest',body)
    duplicate=student.fetch('/api/v1/courses/C1/error-diary/retest',body)
    assert retry['id']==duplicate['id']
    student.fetch('/api/v2/courses/C1/error-diary/retest',body,expected=404)
    observations.append({'case':'native_retest_version_and_idempotency','v1Status':200,'v2Status':404,'duplicateReturnsSameRun':True})

    config={'base':fixture.base,'playwright':sys.argv[4],'deps':str(Path(sys.argv[4]).parent.parent),'app':str(app),'out':str(out),
            'payloads':versions,'originRun':origin,'cookies':[{'name':c.name,'value':c.value,'url':fixture.base} for c in student.jar]}
    node=subprocess.run([sys.argv[3],str(Path(__file__).with_name('verify_diary.mjs'))],input=json.dumps(config),capture_output=True,text=True,cwd=app,timeout=120)
    (out/'browser-console.txt').write_text(node.stdout+'\n'+node.stderr)
    assert node.returncode==0,(node.stdout+node.stderr)[-3000:]
    with fixture.store.connect() as db:db.execute('DELETE FROM access WHERE user=?',(fixture.uid,))
    student.fetch('/api/v1/courses/C1/error-diary',expected=403)
    student.fetch('/api/v1/courses/C1/error-diary/retest',{'run':origin,'index':0,'requestId':'diary-audit-revoked'},expected=403)
    observations.append({'case':'revocation_rechecked','getStatus':403,'retestStatus':403})

    files=['static/js/diario.js','server/application/error_diary.py','server/domain/error_diary.py','server/application/study.py','contracts/error-diary-v1.schema.json','contracts/error-diary-v2.schema.json']
    result={'observedAt':dt.datetime.now(ZoneInfo('Europe/Rome')).isoformat(timespec='seconds'),'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=app,text=True).strip(),
            'environment':'actual composed backend, disposable SQLite and synthetic accounts, loopback only',
            'sourceHashes':{p:hashlib.sha256((app/p).read_bytes()).hexdigest() for p in files},'nativeObservations':observations,
            'browser':json.loads((out/'browser-result.json').read_text()),'productFilesModifiedDuringVerification':False,'providerRequests':0,'baseCommit':'a5863eda94381b11ddfb1f9ac002904c17cb6dff','priorCounterproofSHA256':'d2fd4cc9f43680ef8cdc860e80f455c85e1fc37f43aa3d2848d5cf4dab49ab5b'}
    (out/'counterproof.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'nativeChecks':len(observations),'schemaChecks':result['browser']['schemaChecks'],'browserObservations':result['browser']['observations']},ensure_ascii=False))
finally:fixture.doCleanups()
