"""Prepare Astra's dependent join from exact, coordinator-selected report excerpts.

No provider request, native heartbeat, issue write or agent update. The caller
must first read all eight full reports, then save join-selection.json beside
this script: {observed_at, reviewer, reports:[{role,run_id,report_sha256,excerpts}]}.
Excerpts must occur verbatim in the actual reports. The join is explicitly partial.
"""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import urllib.request
import zipfile
from zoneinfo import ZoneInfo

from broker39 import Broker
from profiles import ROLES, profile
import swarm_runner as sr

HERE=Path(__file__).resolve().parent
COMPANY='f481b77b-34ab-40a9-8e1d-5d7456b74dbd'
PROJECT='090d98eb-333b-4bba-8c95-236e8fd27dae'
SOURCE='08227b5b959fa33e3adceae7f7d6e151e0d5991f'


def sha(b): return hashlib.sha256(b).hexdigest()
def stamp(): return dt.datetime.now(ZoneInfo('Europe/Rome')).isoformat(timespec='seconds')
def get_run(run_id):
    assert sr.valid_uuid(run_id)
    request=urllib.request.Request('http://127.0.0.1:3100/api/heartbeat-runs/'+run_id,headers={'Accept':'application/json'})
    with urllib.request.urlopen(request,timeout=12) as response: return json.load(response)
def once(path,value):
    fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    with os.fdopen(fd,'w') as f: json.dump(value,f,ensure_ascii=False,indent=2); f.write('\n'); f.flush(); os.fsync(f.fileno())


def validate_selection(selection):
    expected=set(ROLES)-{'astra-synthesis'}
    assert isinstance(selection,dict) and set(selection) in ({'observed_at','reviewer','reports'}, {'observed_at','reviewer','reports','coordinator_context'})
    assert isinstance(selection['reviewer'],str) and selection['reviewer'].strip()
    assert isinstance(selection.get('coordinator_context',''),str) and len(selection.get('coordinator_context',''))<=1500
    when=dt.datetime.fromisoformat(selection['observed_at']); assert when.tzinfo is not None
    rows=selection['reports']; assert isinstance(rows,list) and len(rows)==8
    assert {r['role'] for r in rows}==expected
    assert len({r['run_id'] for r in rows})==8
    for row in rows:
        assert set(row)=={'role','run_id','report_sha256','excerpts'}
        assert sr.valid_uuid(row['run_id']) and len(row['report_sha256'])==64
        assert isinstance(row['excerpts'],list) and 1<=len(row['excerpts'])<=8
        assert all(isinstance(s,str) and s.strip() for s in row['excerpts'])
        assert sum(len(s) for s in row['excerpts'])<=1050, 'keep each selected evidence portion bounded'
    return rows


def collect(selection,registry,native_get=get_run,root=HERE.parent):
    rows=validate_selection(selection); files={}; provenance={}; records=[]; text=[]
    expected=set(ROLES)-{'astra-synthesis'}
    assert registry['source_commit']==SOURCE and registry['schema']=='cric.completed-review-collection.v1'
    assert len(registry['workers'])==8 and {r['role'] for r in registry['workers']}==expected
    mapping={r['role']:r for r in registry['workers']}
    for role,entry in mapping.items():
        p=profile(role)
        assert entry['agent_id']==p['agent'] and entry['issue_id']==p['issue'] and entry['ticket']==p['ticket']
        assert entry['generation'] in ('swarm-v1','swarm-v2') and len(entry['config_sha256'])==64
    observed=stamp()
    text.append('# Pacchetto di estratti per la sintesi Astra\nData: '+observed+'\n')
    text.append('COPERTURA: questo pacchetto contiene estratti testuali scelti dal coordinatore dopo lettura degli otto rapporti. Non equivale alla lettura integrale degli otto originali da parte di Astra. La scelta può omettere dettagli; gli originali, gli ID e gli hash restano verificabili. Nessuna approvazione umana o autorizzazione di pubblicazione deriva dal rapporto del modello.\n')
    text.append('Selezione: '+selection['reviewer']+'; osservata '+selection['observed_at']+'.\n')
    if selection.get('coordinator_context'):text.append('\nContesto riferito dal coordinatore, distinto dagli estratti dei worker:\n'+selection['coordinator_context']+'\n')
    for row in rows:
        role=row['role']; p=profile(role); run_id=row['run_id']
        entry=mapping[role]
        role_root=root/entry['generation']/role
        assert sha((role_root/'live-config.json').read_bytes())==entry['config_sha256'], 'collection config changed'
        run_dir=role_root/'live-spool'/run_id
        result=json.loads((run_dir/'result.json').read_text())
        assert dt.datetime.fromisoformat(selection['observed_at'])>=dt.datetime.fromisoformat(result['at']), 'selection predates a report'
        report=(run_dir/'report.md').read_bytes(); report_text=report.decode()
        assert sha(report)==row['report_sha256'], 'selected report hash mismatch'
        assert result['status']=='MODEL_REPORT_READY_REVIEW_REQUIRED' and result['role']==role and result['runId']==run_id
        assert result['sourceSha']==SOURCE and result['model']==p['model'] and result['issueId']==p['issue']
        assert result['requestCount']==3 and len(result['readEvidence'])==2
        assert result['reportMarkdown']==report_text
        assert not (role_root/'live-spool/UNKNOWN.json').exists()
        native=native_get(run_id)
        assert native['agentId']==p['agent'] and native['issueId']==p['issue'] and native['companyId']==COMPANY
        recovery_hash=None
        if native['status']!='succeeded':
            assert native['status']=='failed', 'run is not terminal'
            error=native.get('error') or ''
            assert error.startswith('CRIC handoff requires coordinator: Rejected: native handoff PATCH /api/issues/') and error.endswith('returned HTTP 400'), 'not a handoff-only native failure'
            recovery_path=run_dir/'coordinator-recovery.json'
            recovery=json.loads(recovery_path.read_text())
            assert recovery['status']=='COORDINATOR_HANDOFF_RECOVERED_NATIVE_FAILURE_RETAINED' and recovery['native_run_status']=='failed' and recovery['native_original_failure_preserved'] is True
            assert recovery['failure_stage']=='native_handoff_only' and recovery['failure_http_status']==400 and recovery['new_provider_requests']==0
            assert recovery['run_id']==run_id and recovery['role']==role and recovery['issue_id']==p['issue'] and recovery['report_sha256']==sha(report)
            assert recovery['source_commit']==SOURCE and recovery['issue_status']=='in_review' and recovery['review_owner_agent_id']=='74efe95f-3bea-40c2-b62e-eaf4a204bbe1'
            recovery_hash=sha(recovery_path.read_bytes())
        # Some native heartbeat representations omit the model or expose null.
        # The provider receipts and the completed result are authoritative for
        # which model executed. Do not invent a native model value.
        native_usage=native.get('usageJson') or {}
        if native_usage.get('model') is not None: assert native_usage['model']==p['model']
        provider_ids=[]
        for n in range(1,4):
            receipt=json.loads((run_dir/f'{n:02d}-provider.json').read_text())['response']
            usage=json.loads((run_dir/f'{n:02d}-usage.json').read_text())
            assert receipt['model']==p['model'] and receipt['service_tier']=='default' and receipt['status']=='completed'
            assert usage['billingState']=='usage_received' and usage['providerResponseId']==receipt['id']
            provider_ids.append(receipt['id'])
        source='_sources/'+role+'.md'; files[source]=report
        provenance[source]={'observed_at':observed,'kind':'completed_model_report','source_sha256':sha(report),'run_id':run_id,'model':p['model'],'report_observed_at':result['at'],'source_commit':SOURCE}
        ranges=[]
        for excerpt in row['excerpts']:
            start=report_text.find(excerpt); assert start>=0, 'excerpt is not verbatim from report'
            ranges.append([start,start+len(excerpt)])
        text.append('\n## '+role+' / '+p['ticket']+'\nRun '+run_id+'; rapporto '+result['at']+'; modello '+p['model']+'\nSHA256 rapporto '+sha(report)+'\nStato run nativo: '+native['status']+('; modello completato, sola consegna HTTP400 recuperata dal coordinatore; nessuna nuova inferenza' if recovery_hash else '')+'\n')
        for n,excerpt in enumerate(row['excerpts'],1): text.append('\nEstratto '+str(n)+':\n'+excerpt+'\n')
        records.append({'role':role,'source':source,'sha256':sha(report),'run_id':run_id,'model':p['model'],'report_observed_at':result['at'],'character_ranges':ranges,'native_status':native['status'],'coordinator_recovery_sha256':recovery_hash,'generation':entry['generation'],'native_cost_usd_exact':native_usage.get('costUsdExact'),'native_cost_status':native_usage.get('costStatus'),'cost_is_invoice':False})
    text.insert(2, 'ESECUZIONE: otto rapporti modello con ricevute complete. '+str(sum(r['native_status']=='succeeded' for r in records))+' run nativi succeeded; '+str(sum(r['native_status']=='failed' for r in records))+' failed alla sola consegna HTTP400, recuperati dal coordinatore senza nuova inferenza e senza cambiare lo stato originale. La revisione indipendente del coordinatore root precede ogni avvio Astra.\n')
    joined='\n'.join(text)
    assert len(joined)<=12000, ('join input exceeds bound',len(joined))
    name='review/astra-join.txt'; files[name]=joined.encode()
    provenance[name]={'observed_at':observed,'kind':'coordinator_selected_exact_excerpts','transform':'ordered headers plus exact report character ranges; full original reports are not included in the model read','reviewer':selection['reviewer'],'selection_observed_at':selection['observed_at'],'source_records':records}
    # Keep tool+payload within the explicit bounded runner, before creating config.
    tool={'name':name,'sha256':sha(files[name]),'offset':0,'totalCharacters':len(joined),'text':joined,'provenance':provenance[name]}
    assert len(sr.canonical(tool))<=18000, 'joined source metadata exceeds tool bound'
    return files,provenance,records,len(joined)


def main():
    selection=json.loads((HERE/'join-selection.json').read_text())
    registry=json.loads((HERE/'collection-index.json').read_text())
    files,provenance,records,length=collect(selection,registry)
    inputs=HERE/'inputs-join'; inputs.mkdir(mode=0o700)
    original=HERE.parent/'swarm-v1'/'inputs-final'; archive=inputs/'preview-39.zip'
    shutil.copyfile(original/'preview-39.zip',archive)
    assert sha(archive.read_bytes())==sha((original/'preview-39.zip').read_bytes())
    review=inputs/'join-reports.zip'
    with zipfile.ZipFile(review,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for name,raw in sorted(files.items()): z.writestr(name,raw)
    spec=json.loads((original/'manifest39.json').read_text())
    spec.update(observed_at=stamp(),reviewArchive=review.name,reviewArchiveSha256=sha(review.read_bytes()),reviewFiles={k:sha(v) for k,v in files.items()},provenance=provenance,readPlans={'astra-synthesis':[{'name':'review/astra-join.txt','offset':0,'length':length}]})
    manifest=inputs/'manifest-join.json'; once(manifest,spec)
    broker=Broker(archive,manifest)
    sr.configure_profile('astra-synthesis'); p=profile('astra-synthesis')
    config={'schema':'cric.readonly-swarm.v2','pilot_id':'astra-join-eight-prereview-20261211-002','company_id':COMPANY,'project_id':PROJECT,'agent_id':p['agent'],'issue_id':p['issue'],'task':'astra-synthesis','archive':str(archive),'manifest':str(manifest),'archive_sha256':sha(archive.read_bytes()),'manifest_sha256':sha(manifest.read_bytes()),'expires_at':'2026-12-11T23:59:59+01:00','read_plan':spec['readPlans']['astra-synthesis']}
    sr.validate_config(config)
    target=HERE/'astra-synthesis'; target.mkdir(mode=0o700,exist_ok=True)
    once(target/'live-config.json',config)
    worker=target/'worker'; command='/Library/Frameworks/Python.framework/Versions/3.13/bin/python3 '+str(HERE/'astra_entrypoint.py')+' astra-synthesis'; worker.write_text('#!/bin/sh\nfor argument in "$@"; do\n case "$argument" in --version|--help) exec '+command+' "$@";; esac\ndone\n'+command+' "$@"\nresult=$?\nif [ "$result" -ne 0 ]; then exit "$result"; fi\nexec /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 '+str(HERE/'native_handoff_v3.py')+' astra-synthesis\n'); worker.chmod(0o700)
    record={'observed_at':stamp(),'status':'ASTRA_JOIN_CANDIDATE_PREPARED_ROOT_REVIEW_REQUIRED','model':p['model'],'agent_id':p['agent'],'issue_id':p['issue'],'ticket':p['ticket'],'source_commit':SOURCE,'command':str(worker),'cwd':str(target),'config_sha256':sha((target/'live-config.json').read_bytes()),'records':records,'readCharacters':length,'coverage':'coordinator-selected exact excerpts, not eight reports read in full by Astra','reservedUpperUsd':str(sum(sr.TURN_RESERVES)),'capUsd':str(sr.PILOT_CAP),'providerRequestsDispatched':0,'nativeAdapterChanged':False,'rootReviewGate':'root-join-review.json must match candidate manifest and selection; approval not supplied by this preparer','modelAvailability':'GET_MODELS_REQUIRED_AT_RUNTIME'}
    record['selection_sha256']=sha((HERE/'join-selection.json').read_bytes())
    record['manifest_sha256']=sha(manifest.read_bytes())
    record['entrypoint_sha256']=sha((HERE/'astra_entrypoint.py').read_bytes())
    record['handoff_sha256']=sha((HERE/'native_handoff_v3.py').read_bytes())
    once(HERE/'prepared-astra-join.json',record)
    print(json.dumps(record,ensure_ascii=False))


if __name__=='__main__': main()
