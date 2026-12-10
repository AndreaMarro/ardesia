"""Bind the authenticated new measurements without changing the existing physics or tests."""
import ast
from datetime import datetime, timezone
import hashlib
import importlib
import json
import os
from pathlib import Path
import re
import shutil
import sys

app=Path.cwd()
sys.path.insert(0,str(app))
from tools.corpus_engineering.batches import assert_activity_identity
from tools.corpus_engineering.pipeline import canonical, digest
from tools.corpus_engineering.runtime_fingerprint import runtime_fingerprint
from tools.corpus_engineering.acceptance_withdrawals import load_ledger,acceptance_audit
from tools.corpus_engineering.release_physics import verify

raw=Path('var/neon-observations')
reviews=Path('editorial/reviews')
tools=Path('tools/corpus_engineering')
from check_label import OLD_BLOB, NEW_BLOB, FILE, validate_source, validate_geometry
prior='f7a1de4d30197d184f0ea4cd1efd1266f7c02cdc1eb565d5edc6e4337eae9744'
runtime='5f74a678c57878aad183ff9773e857099ba8478d16e6cec0281e355315b01859'
release='96fe9695a4f5a253d121a4b7438e3c7beda9d912'
old=prior[:4]+'-20261210'
new=runtime[:4]+'-20261210'
scope={'runtimeProfileSha256':runtime,'scientificApproval':False,'publicationAction':'NONE','humanApproval':'NOT_RUN'}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def read(p):
    return json.loads(p.read_bytes())


def save(p, data, compact=False):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text((canonical(data) if compact else json.dumps(data,ensure_ascii=False,indent=2))+'\n')


def replace(path, changes):
    text=path.read_text()
    for before,after in changes.items():
        assert text.count(before)==1,(str(path),before,text.count(before))
        text=text.replace(before,after)
    path.write_text(text)


def constants(path, values):
    text=path.read_text()
    for name,value in values.items():
        text,count=re.subn('^'+name+r'\s*=.*$',name+'='+repr(value),text,flags=re.M)
        assert count==1,(str(path),name,count)
    path.write_text(text)


def visibility(family):
    previous=reviews/(family+'-'+old)
    folder=reviews/(family+'-'+new)
    shutil.copytree(raw/family,folder,ignore=shutil.ignore_patterns('*.log'))
    reference=read(previous/'manifest.json')
    visual=ack['families'][family]
    for name,expected in visual['selected'].items():
        assert sha(folder/name)==expected,(family,name)
    assert visual['selected'] and ack['runtime']==runtime
    info={'releaseCommit':release,**scope,'reviewer':ack['reviewer'],'inspection':ack['observations'],
          'selectedVisualInspection':visual['selected'],'fullFrameComparisonSha256':sha(folder/'frame-comparison.json'),
          'limits':'Only the stated views, controls, screen sizes and native/fallback modes were measured.'}
    if family.startswith('c1-grouped'):
        browser=read(folder/'browser-raw.json'); geometry=read(folder/'geometry-raw.json')
        labels=read(folder/'label-projection.json'); viewport=read(folder/'viewport.json')
        rows=browser['cases']; history=read(previous/'geometry-raw.json')
        assert browser['runtimeProfileBefore']==browser['runtimeProfileAfter']==geometry['runtimeBefore']==geometry['runtimeAfter']==runtime
        assert browser['terminalStatus']=='COMPLETED' and not browser['errors']
        assert len(rows)==len({(r['id'],r['width'],r['fallback'],r['x'],r['requestedTime']) for r in rows})==352
        assert len({r['id'] for r in rows})==26 and all(sha(folder/Path(r['screenshot']).name)==r['screenshotSha256'] for r in rows)
        assert len(geometry['frames'])==1245 and sum(r['arrows'] for r in geometry['summary'])==1176
        comparison=validate_geometry(history,geometry)
        info['independentEndpointGeometry']=comparison
        scoped_proof['geometry']=comparison
        assert labels['actualNativeCases']==176 and not labels['candidates']
        assert viewport['allCompleteGlyphMeshesInsideViewport'] is True
        info.update(terminalReview='PASS_AI_BOUNDED_LAYOUT',browser={'realCases':len(rows),'ids':26,'protocolSha256':sha(folder/'browser-canary.mjs')},
                    geometry={'states':1245,'signedArrows':1176,'allSignedGeometryMatchesIndependentHistoricalMatrix':True},
                    nativeLabelProjection={'cases':176,'candidates':[]},viewport={'allCompleteGlyphMeshesInsideViewport':True})
    else:
        browser=read(folder/'diagnostic.json'); rows=browser['cases']; geom=read(folder/'complete-glyph-geometry.json')['summary']
        assert browser['diagnosticStatus']=='COMPLETED' and not browser['errors'] and browser['runtimeFingerprint']['sha256']==runtime
        assert len(rows)==len({(r['edition'],r['width'],r['fallback'],r['angle']) for r in rows})==128
        assert all(sha(folder/Path(r[k+'File']).name)==r[k+'Sha256'] for r in rows for k in ('stage','instrument'))
        assert geom['nativeConfigurations']==32 and geom['forceGlyphs']==64 and not geom['shaftRimOcclusions']
        assert all(geom[k] is True for k in ('allTipsUnoccluded','allHeadVerticesUnoccluded','allCenterlinesUnoccluded','allEntireGlyphMeshesInsideViewport'))
        info.update(terminalReview='PASS_AI_BOUNDED_VISIBILITY',realConsumerCases=128,geometry=geom)
    save(folder/'review.json',info)
    manifest={**scope,'purpose':reference['purpose'],'historicalSourceCommit':release,
              'historicalManifestPath':str(previous/'manifest.json'),'historicalManifestSha256':sha(previous/'manifest.json'),
              'reviewSha256':sha(folder/'review.json')}
    if 'historicalIndependentAReferences' in reference:
        manifest['historicalIndependentAReferences']=reference['historicalIndependentAReferences']
    manifest['files']={p.name:sha(p) for p in sorted(folder.iterdir()) if p.is_file()}
    save(folder/'manifest.json',manifest)
    return folder


def matrix(name, dirs, extra=None):
    previous=reviews/'evidence'/(name+'-'+old)/'manifest.json'
    target=reviews/'evidence'/(name+'-'+new)
    target.mkdir(parents=True)
    files=[]
    for row in read(previous)['files']:
        name=row['name']
        src,=[d/name for d in dirs if (d/name).is_file()]
        shutil.copyfile(src,target/name)
        files.append(dict(row,sha256=sha(target/name)))
    result={'purpose':'REOBSERVED_SELECTED_FRAME_MATRIX','historicalSourceCommit':release,'historicalManifestPath':str(previous),
            'historicalManifestSha256':sha(previous),**scope,'files':files,**(extra or {})}
    save(target/'manifest.json',result)
    return sha(target/'manifest.json')


def record_family(family, count, filename, report_name='consumer.json'):
    script=Path('tests/corpus')/('browser-'+family+'.mjs')
    stage=raw/family
    prov=read(stage/'provenance.json'); proof=read(stage/report_name)
    assert prov['runtime']==runtime and prov['sourceCommit']==release and prov['exitCode']==0
    assert sha(script)==prov['originalProtocolSha256'] and sha(stage/script.name)==prov['actualProtocolSha256']==proof['protocolSha256']
    expected_code=script.read_text().replace(prior,runtime)
    if OLD_BLOB in expected_code:
        assert expected_code.count(OLD_BLOB)==1 and FILE in expected_code
        expected_code=expected_code.replace(OLD_BLOB,NEW_BLOB)
    assert (stage/script.name).read_text()==expected_code
    assert len(proof['cases'])==count and proof['terminalStatus']=='PASS' and not proof['errors']
    shutil.copyfile(stage/script.name,script)
    saved=reviews/filename
    shutil.copyfile(stage/report_name,saved)
    return sha(script),sha(saved)


fingerprint=runtime_fingerprint(app)
assert read(raw/'fingerprint.json')==fingerprint and fingerprint['sha256']==runtime
scoped_proof=validate_source(fingerprint)
ack=read(Path('../.github/cric-assemble/inspection.json'))
current=reviews/'current'/runtime
current.mkdir(parents=True,exist_ok=True)
save(current/'specialist-producer-receipts.json',read(raw/'receipts.json'))
if (raw/'bench-recovery.json').is_file():
    save(current/'individual-bench-recovery.json',read(raw/'bench-recovery.json'))
save(current/'inspection.json',ack)
pressure=read(Path(os.environ['RUNNER_TEMP'])/'accepted047/ricevuta-verificata.json')
pressure_views=read(Path(os.environ['RUNNER_TEMP'])/'accepted047/vista/index.json')
observed_047={name:checksum for sheet in pressure_views.values() for name,checksum in sheet['sources'].items()}
assert pressure['png']==len(observed_047)==188 and ack['families']['pressure047']['selected']==observed_047
assert ack['producerCommit']==release and ack['previousRuntime']==prior
save(current/'pressure047-receipt.json',pressure)
c1=visibility('c1-grouped-visibility-independent')
normal=visibility('normal-visibility-independent')
force='experiments-force-work-corrected-048'
energy='experiments-energy-momentum-corrected-049'
clock='experiments-collision-clock-049-supplement'
ind='experiment-revisions-independent'
grouped=matrix('c1-corrected-048-049',[raw/force,raw/energy,c1])
clock_assets=matrix('collision-clock-049',[raw/clock])
clock_protocol,clock_proof=record_family(clock,24,clock+'.json')
rev_protocol,rev_proof=record_family(ind,58,'experiments-revisions-118-119-140-independent-browser.json','report.json')
matrix('revisions-118-119-140',[raw/ind],{'rawProofSha256':rev_proof})
constants(tools/'experiments_revision_review.py',{'REVIEWED_RUNTIME':runtime,'READ_PROOF_SHA256':rev_proof,'READ_PROTOCOL_SHA256':rev_protocol})
force_verifier=tools/'experiments_forces_revision_verifier.py'
constants(force_verifier,{'READ_NORMAL_VISIBILITY_MANIFEST_SHA256':sha(normal/'manifest.json')})
replace(force_verifier,{'normal-visibility-independent-'+old:'normal-visibility-independent-'+new})
regpath=Path('editorial/batches/registry.json')
registry=read(regpath)
specs={s['id']:s for s in registry['activityBatches']}
basic=[('bench-fields-optics','bench-fields-optics-036',22),
       ('experiments-kinematics','experiments-kinematics-039',66),
       ('experiments-accelerated','experiments-accelerated-040',52),
       (force,force,68),(energy,energy,104)]
for family,batch,count in basic:
    tool=tools/(specs[batch]['verifier']+'.py')
    previous=next(ast.literal_eval(n.value) for n in ast.parse(tool.read_text()).body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='READ_RUNTIME')
    mismatches={key:(val,fingerprint['files'][key]) for key,val in previous.items() if fingerprint['files'][key]!=val}
    if FILE in previous:
        assert mismatches=={FILE:(OLD_BLOB,NEW_BLOB)} and scoped_proof['geometry']['labelOnlyFrames']==9
        replace(tool,{OLD_BLOB:NEW_BLOB})
    else:
        assert not mismatches, 'Scientific input changed outside the observed apparatus: '+batch
    protocol,proof=record_family(family,count,batch+'-browser.json')
    pins={'READ_RUNTIME_PROFILE_SHA256':runtime,'READ_BROWSER_PROOF_SHA256':proof,'READ_BROWSER_PROTOCOL_SHA256':protocol}
    folders=[]
    if batch in (force,energy):
        folders=['c1-corrected-048-049'];pins['READ_EVIDENCE_MANIFEST_SHA256']=grouped
    if batch==force:
        folders.append('c1-grouped-visibility-independent')
        pins['READ_LAYOUT_MANIFEST_SHA256']=sha(c1/'manifest.json')
    if batch==energy:
        folders.append('collision-clock-049')
        pins.update(READ_CLOCK_MANIFEST_SHA256=clock_assets,READ_CLOCK_PROOF_SHA256=clock_proof,READ_CLOCK_PROTOCOL_SHA256=clock_protocol)
    constants(tool,pins)
    if folders:replace(tool,{name+'-'+old:name+'-'+new for name in folders})

capture=reviews/'current/035'/runtime
shutil.copytree(raw/'bench035',capture,ignore=shutil.ignore_patterns('*.log'))
captured=read(capture/'capture.json')
reviewed_benches=ack['families']['bench035']['selected']
assert set(reviewed_benches)==set(read(capture/'report.json')['imageSha256ByName'])
assert all(sha(capture/name)==expected for name,expected in reviewed_benches.items())
assert captured['commit']==release and captured['runtime']==runtime and captured['reportSha256']==sha(capture/'report.json')
replace(tools/'bench_mechanics_fluids_activity_verifier.py',{prior:runtime})
constants(tools/'replay_benches_035.py',{'CAPTURE_SOURCE_COMMIT':release,'CAPTURE_RUNTIME_SHA':runtime,
       'CAPTURE_MANIFEST_SHA':sha(capture/'capture.json'),'CAPTURE_REPORT_SHA':sha(capture/'report.json')})
test=Path('tests/corpus/test_bench_mechanics_fluids_current_replay.py')
replace(test,{prior:runtime});constants(test,{'DIGEST':sha(capture/'report.json')})
batches=[b for _,b,_ in basic]+['bench-mechanics-fluids-035','experiments-foundations-revision-118','experiments-vectors-revision-119','experiments-forces-revision-140']
for batch in batches:
    spec=specs[batch];mod=importlib.import_module('tools.corpus_engineering.'+spec['verifier'])
    edition=Path('content')/('banchi.json' if batch.startswith('bench') else 'esperienze-C1.json')
    src={r['id']:r for r in read(edition) if r['id'] in spec['activityIds']}
    assert set(src)==set(spec['activityIds'])
    if 'revisionPackage' in spec:
        pkg=read(Path('editorial/batches')/(spec['revisionPackage']+'.json'))
        binds=read(Path('editorial/batches')/(spec['revisionPackage']+'-bindings.json'))
        result=mod.report(src,pkg,binds)
        assert_activity_identity(result['records'],set(src),src,{r['id']:r for r in pkg['records']},{r['id']:r for r in binds})
    else:
        result=mod.report(src)
        assert_activity_identity(result['records'],set(src),src)
    assert all(r['ok'] is True for r in result['records']),(batch,[(r['id'],r.get('errors')) for r in result['records'] if not r['ok']])
    save(reviews/(batch+'.json'),result,True)
    if 'revisionPackage' not in spec:save(reviews/(batch+'-originals.json'),result,True)
    print('Independent recorded science',batch,len(src),flush=True)

oldref=registry['acceptanceWithdrawals']
ledgerpath=Path(oldref['path'])
assert sha(ledgerpath)==oldref['sha256']
archive=Path('editorial/acceptance/archive')/'withdrawals-v1-f7a1.json'
assert not archive.exists()
shutil.copyfile(ledgerpath,archive)
ledger=read(ledgerpath);closures=[]
assert len(ledger['withdrawals'])==6
for row in ledger['withdrawals']:
    key=row['recordId'];last=row['closure'];batch=row['batchId'];spec=specs[batch]
    assert last['runtimeSha256']==prior
    try:acceptance_audit(spec,{key},app)
    except ValueError as exc:assert 'runtime is stale' in str(exc)
    else:raise ValueError('Previous closure improperly accepted')
    proof_path=Path(last['scientificReport']['path']);report=read(proof_path)
    matched,=[r for r in report['records'] if r['id']==key]
    assert matched['ok'] is True
    row['closure']={**last,'runtimeSha256':runtime,'closedAt':datetime.now(timezone.utc).isoformat().replace('+00:00','Z'),
        'reviewer':'CRIC integration of independent app, geometry and physics checks',
        'reason':'Renewed this individual record after the browser, geometry and installed-science replays on the recorded endpoint-label runtime.',
        'scientificReport':{'path':str(proof_path),'sha256':sha(proof_path)}}
    closures.append({'recordId':key,'batch':batch,'withdrawalSha256':digest({k:v for k,v in row.items() if k!='closure'}),
        'oldClosureSha256':digest(last),'currentClosureSha256':digest(row['closure']),'currentReportSha256':sha(proof_path)})
save(ledgerpath,ledger,True)
replace(regpath,{oldref['sha256']:sha(ledgerpath)})
currentref=read(regpath)['acceptanceWithdrawals']
for row in ledger['withdrawals']:
    audit=acceptance_audit(specs[row['batchId']],{row['recordId']},app)
    assert len(audit['withdrawals'])==1 and audit['withdrawals'][0]['closure']['runtimeSha256']==runtime
save(current/'six-acceptance-closures.json',{'priorLedger':oldref,'currentLedger':currentref,'priorLedgerPath':str(archive),
     'runtimeSha256':runtime,'closures':closures,'humanApproval':'NOT_RUN','publicationAction':'NONE'})
save(current/'installed-science.json',verify(runtime),True)
save(current/'endpoint-label.json',scoped_proof)
assert runtime_fingerprint(app)==fingerprint
