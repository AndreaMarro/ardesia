"""Exercise the preview adapter against an unmodified Core and isolated SQLite."""
import os,sys,json,tempfile,threading,subprocess,hashlib
from pathlib import Path
from http.server import ThreadingHTTPServer
ROOT=Path(__file__).resolve().parents[1]
RECEIPT=ROOT/'docs/evidence/revisione-didattica-20261204/core-adapter-receipt.json'
sys.path.insert(0,str(ROOT))
JS=r'''
import {readFile} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const root=process.env.TEST_ROOT, base=process.env.TEST_BASE;
const url=p=>pathToFileURL(root+'/'+p).href;
const vol=(await readFile(root+'/multidiscipline/static/js/galleggiamento.js','utf8')).replace("'/js/banchi/misure.js'",JSON.stringify(url('static/js/banchi/misure.js')));
const volurl='data:text/javascript;base64,'+Buffer.from(vol).toString('base64');
const source=(await readFile(root+'/preview/revisione/core-adapter.js','utf8'))
 .replace("'/js/banchi/voci/modelli/C2.js'",JSON.stringify(url('static/js/banchi/voci/modelli/C2.js')))
 .replace("'/multidiscipline/js/galleggiamento.js'",JSON.stringify(volurl));
const moduleurl='data:text/javascript;base64,'+Buffer.from(source).toString('base64');
const realFetch=globalThis.fetch;
let cookie='',dropNextSave=false;
globalThis.fetch=async(path,options={})=>{
 const headers={...options.headers,...(cookie?{Cookie:cookie}:{})};
 const response=await realFetch(base+path,{...options,headers});
 const newCookie=response.headers.get('set-cookie'); if(newCookie)cookie=newCookie.split(';')[0];
 if(dropNextSave && path==='/api/v1/resource-cases/cases') {dropNextSave=false;await response.text();throw new Error('test: saved but response lost');}
 return response;
};
const a=await import(moduleurl);
const proofs=[];
if(process.env.TEST_PHASE==='revoked') {
 await a.signIn('alice@example.test','A-strong-test-password');
 await assert.rejects(a.caseSpecification(),e=>e.status===403);
 await assert.rejects(a.openCase(process.env.TEST_CASE),e=>e.status===409);
 console.log(JSON.stringify({proofs:['revoked access rejects specification','revoked case cannot reopen']}));
} else {
 for(const [density,volume,immersed,emerged] of [[800,450,360,90],[900,450,405,45],[900,500,450,50]]) {
  const r=a.measureBuoyancy(density,volume);assert.equal(r.immersed,immersed);assert.equal(r.emerged,emerged);assert.equal(r.immersed+r.emerged,volume);
 }
 assert.throws(()=>a.measureBuoyancy(1050,450));assert.throws(()=>a.measureBuoyancy(800,451));
 proofs.push('native model: 450/800, 450/900, 500/900 and parameter bounds');
 await a.connectCore();await assert.rejects(a.caseSpecification(),e=>e.status===403);
 proofs.push('guest cannot open protected experiment');
 await a.signIn('alice@example.test','A-strong-test-password');
 const original=await a.originalMaterial();assert.equal(original.id,'C2-E007');
 const trace=Object.freeze({answer:'50',attempts:Object.freeze([Object.freeze({value:'450',assisted:false,correct:false}),Object.freeze({value:'50',assisted:true,correct:true})]),hintsOpened:1,solutionOpened:true,densityPrediction:'Emergerà meno volume',volumeAnswer:'volume-doubles',variant:'affiancata'});
 const noteInput=Object.freeze({prediction:'360 cm³ emersi',personalNote:'Avevo confuso il volume immerso con quello emerso. A 900 kg/m³ emergono 45 cm³.',trace});
 assert.deepEqual(a.decodeNotebookNote(a.encodeNotebookNote(noteInput)),{prediction:noteInput.prediction,reflection:noteInput.personalNote,personalNote:noteInput.personalNote,trace});
 assert.throws(()=>a.encodeNotebookNote({trace:{...trace,hintsOpened:3}}));
 assert.throws(()=>a.encodeNotebookNote({trace:{...trace,volumeAnswer:'invented'}}));
 assert.equal(a.decodeNotebookNote(a.encodeNotebookNote(noteInput)).trace.volumeAnswer,'volume-doubles');
 proofs.push('trace encode/decode is lossless on frozen input; original answer, attempts, assistance, solution, density prediction and variant preserved');
 const command={density:900,volume:450,step:'variazione',stepTitle:'Controllo il risultato',...noteInput};
 const first=await a.saveNotebook(command);const duplicate=await a.saveNotebook(command);assert.equal(first.id,duplicate.id);
 const opened=await a.openCase(first.id);assert.equal(opened.resume.density,900);assert.equal(opened.resume.volume,450);assert.equal(opened.resume.step,5);assert.equal(opened.resume.prediction,command.prediction);assert.equal(opened.resume.reflection,command.personalNote);assert.deepEqual(opened.resume.trace,trace);assert.equal(opened.resume.stepId,'variazione');
 proofs.push('save/read actual Core case, note, parameters and resume step; identical save one receipt');
 const reload=await import(moduleurl+'#fresh-page');await reload.connectCore();const restored=await reload.openCase(first.id);assert.deepEqual(restored,opened);
 proofs.push('new module/page state restores from Core without browser storage');
 const lost={...command,density:800,personalNote:'Secondo appunto dopo una risposta interrotta.'};dropNextSave=true;
 await assert.rejects(reload.saveNotebook(lost),e=>e.status===0);
 const afterLoss=await reload.saveNotebook(lost);assert.ok(afterLoss.id);
 const notebook=await reload.listNotebook();assert.equal(notebook.cases.length,2);
 const spec=await reload.caseSpecification();
 await globalThis.fetch('/api/v1/resource-cases/cases',{method:'POST',headers:{'Content-Type':'application/json','X-Astra-Request':'1'},body:JSON.stringify({requestId:'old-unrelated',title:'Galleggiamento · appunto storico',note:'Un caso non appartenente alla nuova proposta.',case:spec.initialCase})});
 assert.equal((await reload.listNotebook()).cases.length,2);
 proofs.push('review tag excludes an unrelated older case with the same title prefix');
 proofs.push('server commit then lost response: retry reconciles without duplicate');
 // Change the shared cookie without reconnecting the first consumer.
 await reload.signIn('bob@example.test','B-strong-test-password');
 await assert.rejects(a.saveNotebook(command),e=>e.status===409);
 await assert.rejects(reload.openCase(first.id),e=>e.status===404);
 await assert.rejects(reload.caseSpecification(),e=>e.status===403);
 proofs.push('account switch denies stale consumer; other account cannot read case or protected resource');
 await reload.signOut();await assert.rejects(reload.listNotebook(),e=>e.status===401);
 proofs.push('signed-out notebook denied');
 console.log(JSON.stringify({proofs,case:first.id}));
}
'''
with tempfile.TemporaryDirectory(prefix='cric-review-adapter-') as tmp:
    os.environ['ASTRA_DATA']=tmp
    os.environ['ASTRA_HOSTED']='0'
    os.environ['ASTRA_HTTPS']='0'
    from server import store
    from tools.revision_preview import preview_handler
    store.initialize()
    with store.connect() as db:
        for uid,pwd in [('alice','A-strong-test-password'),('bob','B-strong-test-password')]:
            db.execute("INSERT INTO users VALUES(?,?,?,'studente',1)",(uid,uid+'@example.test',store.password_hash(pwd)))
        db.execute("INSERT INTO access VALUES('alice','C2','verifica')")
    server=ThreadingHTTPServer(('127.0.0.1',0),preview_handler())
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    env={**os.environ,'TEST_ROOT':str(ROOT),'TEST_BASE':'http://127.0.0.1:'+str(server.server_port)}
    try:
        r=subprocess.run(['node','--input-type=module','-e',JS],env=env,capture_output=True,text=True,check=True)
        first=json.loads(r.stdout)
        with store.connect() as db:
            counts={name:db.execute('SELECT COUNT(*) FROM '+name).fetchone()[0] for name in ('resource_case_documents','reads','attempts','lab_events')}
            assert counts=={'resource_case_documents':3,'reads':0,'attempts':0,'lab_events':0},counts
            db.execute("DELETE FROM access WHERE user='alice'")
        r=subprocess.run(['node','--input-type=module','-e',JS],env={**env,'TEST_PHASE':'revoked','TEST_CASE':first['case']},capture_output=True,text=True,check=True)
        revoked=json.loads(r.stdout)
        receipt={'status':'PASS','baseline':'77ce411db3b95afd45cb2a3ebe51588cbdded07c','adapter_path':'preview/revisione/core-adapter.js','adapter_sha256':hashlib.sha256((ROOT/'preview/revisione/core-adapter.js').read_bytes()).hexdigest(),'launcher_sha256':hashlib.sha256((ROOT/'tools/revision_preview.py').read_bytes()).hexdigest(),'proofs':first['proofs']+revoked['proofs'],'counts_after_roundtrip':counts,'limits':['HTTP+Node module test, not browser usability evidence','isolated synthetic SQLite; no production request','Core schema and solver unchanged; APIs delegated through local preview launcher','no publication or pedagogical acceptance']}
        RECEIPT.write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
        print(json.dumps(receipt,indent=2,ensure_ascii=False))
    except subprocess.CalledProcessError as e:
        print(e.stdout);print(e.stderr);raise
    finally:
        server.shutdown();server.server_close();thread.join()
