import test from 'node:test';
import assert from 'node:assert/strict';
import {webcrypto} from 'node:crypto';
import {createReviewClient} from '../preview/daiana/review-client.js';

if(!globalThis.crypto)globalThis.crypto=webcrypto;
const copy=value=>value==null?value:JSON.parse(JSON.stringify(value));

function memory(){
  const meta=new Map(),states=new Map(),images=new Map();let sequence=Promise.resolve();
  const storage={fail:false,
    async meta(key){return copy(meta.get(key)||null);},async setMeta(key,value){if(storage.fail)throw new Error('Spazio locale esaurito');meta.set(key,copy(value));},
    async state(id){await sequence;return copy(states.get(id)||null);},
    mutate(id,fn){const work=sequence.then(()=>{if(storage.fail)throw new Error('Spazio locale esaurito');const value=copy(states.get(id)||{profile:null,records:{},queue:[],conflicts:[]});fn(value);states.set(id,value);return copy(value);});sequence=work.catch(()=>{});return work;},
    async images(id){return [...images.values()].filter(row=>row.owner===id).map(copy);},
    async image(id,key){return copy(images.get(id+'/'+key)||null);},
    async saveImage(id,value){if(storage.fail)throw new Error('Spazio locale esaurito');const row={...copy(value),key:id+'/'+value.ref.id,owner:id};images.set(row.key,row);return copy(row);},
    dump(){return JSON.stringify({meta:[...meta],states:[...states],images:[...images]});},
  };return storage;
}

function service(){
  const profiles=new Map(),codes=new Map(),records=new Map(),receipts=new Map(),images=new Map();
  let serial=0;
  const control={offline:false,loseReceipt:false,pause:null,calls:[]};
  const response=(body,status=200)=>({ok:status<400,status,async json(){return copy(body);}});
  const rows=id=>[...(records.get(id)||new Map()).values()].sort((a,b)=>a.key.localeCompare(b.key));
  function browser(){
    let active=null,scope=null;
    return async(url,init={})=>{
      if(control.offline)throw new TypeError('offline');
      const parsed=new URL(url,'https://review.test'),tail=parsed.pathname.replace('/api/v1/review/',''),body=init.body?JSON.parse(init.body):null;
      control.calls.push({tail,post:!!body,body:copy(body)});
      if(tail==='me')return response({profile:profiles.get(active)||null,sessionScope:scope,enabled:true});
      if(tail==='join'){
        if(active&&init.headers['X-Officina-Session']!==scope)return response({error:'Sessione cambiata'},409);
        const id='person-'+(++serial),profile={id,name:body.name,role:body.role,createdAt:'2026-12-07T10:00:00Z',updatedAt:'2026-12-07T10:00:00Z'};
        active=id;scope='session-'+serial;profiles.set(id,profile);records.set(id,new Map());codes.set('secret-'+id,id);
        return response({profile,resumeCode:'secret-'+id,sessionScope:scope});
      }
      if(tail==='resume'){
        const id=codes.get(body.code);if(!id)return response({error:'Codice non valido'},401);
        active=id;scope='session-resume-'+(++serial);return response({profile:profiles.get(id),sessionScope:scope});
      }
      if(!active)return response({error:'Accesso richiesto'},401);
      if(init.headers['X-Officina-Review']&&init.headers['X-Officina-Review']!==active)return response({error:'Persona cambiata'},409);
      if(body&&init.headers['X-Officina-Session']!==scope)return response({error:'Sessione cambiata'},409);
      if(tail==='logout'){active=null;scope=null;return response({ok:true});}
      if(tail==='rotate-code'){
        for(const [code,id]of codes)if(id===active)codes.delete(code);
        const code='rotated-'+(++serial);codes.set(code,active);return response({resumeCode:code,profile:profiles.get(active),sessionScope:scope});
      }
      if(tail==='records'&&!body){
        const all=rows(active).filter(row=>row.key>(parsed.searchParams.get('cursor')||''));
        return response({records:all.slice(0,12),nextCursor:all.length>12?all[11].key:null});
      }
      if(tail==='records'&&body){
        const target=active,results=[];
        for(const op of body.records){
          const key=target+'/'+op.requestId,fingerprint=JSON.stringify(op);
          if(receipts.has(key)){
            assert.equal(receipts.get(key).fingerprint,fingerprint,'retry must keep its exact payload');results.push(copy(receipts.get(key).result));continue;
          }
          const existing=records.get(target).get(op.key),revision=existing?.revision||0;
          let result;
          if(op.forceVariant||revision!==op.baseRevision){
            const variant={key:'conflict:'+op.requestId,revision:1,updatedAt:new Date().toISOString(),value:{...copy(op.value),type:'conflict',originalType:op.value.type,conflictOf:op.key,conflictingRevision:revision}};
            records.get(target).set(variant.key,variant);result={outcome:'conflict',requestId:op.requestId,record:existing||null,variant};
          }else{
            const record={key:op.key,revision:revision+1,value:copy(op.value),updatedAt:new Date().toISOString()};records.get(target).set(op.key,record);result={outcome:'saved',requestId:op.requestId,record};
          }
          receipts.set(key,{fingerprint,result:copy(result)});results.push(result);
        }
        if(control.pause){const pause=control.pause;control.pause=null;pause.started();await pause.wait;}
        if(control.loseReceipt){control.loseReceipt=false;throw new TypeError('lost response');}
        return response({results});
      }
      if(tail==='blobs'&&body){
        const key=active+'/'+body.id;let row=images.get(key);
        if(body.phase==='open'){
          row ||= {ref:{id:body.id,sha256:body.sha256,mime:body.mime,size:body.size},parts:new Map(),complete:false};images.set(key,row);
          return response({ref:row.ref,partSize:192*1024,parts:[...row.parts.keys()],complete:row.complete});
        }
        if(!row)return response({error:'Immagine assente'},404);
        if(body.phase==='part'){row.parts.set(body.part,body.data);return response({part:body.part});}
        if(body.phase==='complete'){row.complete=true;return response({ref:row.ref,complete:true});}
      }
      if(tail.startsWith('blobs/')&&!body){
        const row=images.get(active+'/'+tail.slice(6)),part=Number(parsed.searchParams.get('part')||0);
        if(!row?.complete)return response({error:'Immagine assente'},404);
        return response({ref:row.ref,partSize:192*1024,part,data:row.parts.get(part)});
      }
      return response({error:'Route assente'},404);
    };
  }
  return {browser,control,rows,profiles};
}

function make(server,storage=memory(),fetch=server.browser()){
  return {client:createReviewClient({storage,fetch,broadcast:false,deviceId:'test-device'}),storage,fetch};
}
const value=text=>({type:'feedback-draft',resourceId:'C1-L01',sourceCommit:'a'.repeat(40),text});
async function join(client){await client.ready();return client.join({name:'Alice',role:'tutor'});}

test('each input is durable; unsent changes coalesce; automatic push does not re-download every page',async t=>{
  const server=service(),{client,storage}=make(server);t.after(()=>client.dispose());const joined=await join(client);
  for(const text of ['P','Po','Poc','Poco chiaro'])await client.put('draft:C1-L01',value(text));
  assert.equal((await storage.state(joined.profile.id)).queue.length,1);
  assert.equal(client.status().pending,1);const before=server.control.calls.length;
  await client.sync({pull:false});
  const calls=server.control.calls.slice(before);
  assert.equal(calls.filter(call=>call.tail==='records'&&!call.post).length,0);
  assert.equal(calls.filter(call=>call.tail==='records'&&call.post).length,1);
  assert.equal(server.rows(joined.profile.id)[0].value.text,'Poco chiaro');
  assert.equal(client.status().state,'synced');assert.equal(client.status().pending,0);
});

test('offline reopen retains the last text and a new device reads only server-confirmed feedback',async t=>{
  const server=service(),first=make(server);const joined=await join(first.client);server.control.offline=true;
  await first.client.put('draft:C1-L01',value('Ultimo carattere Ω'));await first.client.sync();
  assert.equal(first.client.status().state,'offline');first.client.dispose();
  const reopened=make(server,first.storage,first.fetch);t.after(()=>reopened.client.dispose());
  await reopened.client.ready();assert.equal(reopened.client.get('draft:C1-L01').value.text,'Ultimo carattere Ω');
  server.control.offline=false;await reopened.client.sync();
  const phone=make(server);t.after(()=>phone.client.dispose());await phone.client.resume(joined.resumeCode);
  assert.equal(phone.client.profile.id,joined.profile.id);assert.equal(phone.client.get('draft:C1-L01').value.text,'Ultimo carattere Ω');
  assert.equal(phone.client.status().pending,0);
});

test('editing during an in-flight save rebases only its own successor, preserving the final input',async t=>{
  const server=service(),{client}=make(server);t.after(()=>client.dispose());const joined=await join(client);
  await client.put('draft:C1-L01',value('Prima'));
  let entered,release;const started=new Promise(resolve=>entered=resolve),wait=new Promise(resolve=>release=resolve);
  server.control.pause={started:entered,wait};const syncing=client.sync({pull:false});await started;
  await client.put('draft:C1-L01',value('Seconda'));await client.put('draft:C1-L01',value('Finale'));
  release();await syncing;
  const record=server.rows(joined.profile.id)[0];assert.equal(record.revision,2);assert.equal(record.value.text,'Finale');
  assert.equal(client.status().pending,0);assert.equal(client.status().conflicts,0);
});

test('lost response retries the exact operation without duplicate events or data loss',async t=>{
  const server=service(),{client}=make(server);t.after(()=>client.dispose());const joined=await join(client);
  await client.put('draft:C1-L01',value('Salvato ma ricevuta persa'));server.control.loseReceipt=true;
  await client.sync({pull:false});assert.equal(client.status().state,'offline');assert.equal(client.status().pending,1);
  await client.put('draft:C1-L01',value('Modifica dopo la perdita'));await client.sync();
  assert.equal(server.rows(joined.profile.id)[0].revision,2);assert.equal(client.get('draft:C1-L01').value.text,'Modifica dopo la perdita');
  assert.equal(client.status().pending,0);
});

test('competing devices keep a conflict variant and never silently overwrite the other edit',async t=>{
  const server=service(),desktop=make(server),phone=make(server);t.after(()=>{desktop.client.dispose();phone.client.dispose();});
  const joined=await join(desktop.client);await phone.client.resume(joined.resumeCode);
  await desktop.client.put('draft:C1-L01',value('Osservazione desktop'));
  await phone.client.put('draft:C1-L01',value('Osservazione telefono'));
  await desktop.client.sync();await phone.client.sync();
  assert.equal(phone.client.status().state,'conflict');assert.equal(phone.client.status().pending,0);
  assert.equal(phone.client.get('draft:C1-L01').value.text,'Osservazione desktop');
  assert.equal(phone.client.list().find(row=>row.value.type==='conflict').value.text,'Osservazione telefono');
  assert.equal(server.rows(joined.profile.id).length,2);
  await desktop.client.sync();assert.equal(desktop.client.status().state,'conflict');
});

test('another tab changing the Core identity freezes the old client and preserves its export',async t=>{
  const server=service(),browser=server.browser(),first=make(server,memory(),browser),other=make(server,memory(),browser);
  t.after(()=>{first.client.dispose();other.client.dispose();});const joined=await join(first.client);
  await first.client.put('draft:C1-L01',value('Solo Alice'));
  await other.client.ready();const bob=await other.client.join({name:'Bob',role:'studente'});
  await first.client.sync();assert.equal(first.client.profile.id,joined.profile.id);assert.equal(first.client.status().identityChanged,true);
  await assert.rejects(first.client.put('draft:other',value('Non attribuire')),/persona collegata/);
  assert.equal((await first.client.exportArchive()).records[0].value.text,'Solo Alice');assert.equal(server.rows(bob.profile.id).length,0);
  await first.client.resume(joined.resumeCode);assert.equal(first.client.status().identityChanged,false);
  assert.equal(server.rows(joined.profile.id)[0].value.text,'Solo Alice');
});

test('a local storage failure is visible and the volatile draft remains exportable',async t=>{
  const server=service(),{client,storage}=make(server);t.after(()=>client.dispose());await join(client);storage.fail=true;
  await assert.rejects(client.put('draft:C1-L01',value('Da non perdere')),/Spazio locale/);
  assert.equal(client.status().state,'error');assert.equal(client.status().pending,1);
  assert.equal((await client.exportArchive()).records[0].value.text,'Da non perdere');
  storage.fail=false;await client.sync();assert.equal(client.status().pending,0);assert.equal(client.get('draft:C1-L01').value.text,'Da non perdere');
});

test('backup and cached identity contain no recovery code or session scope; imports cannot relabel a person',async t=>{
  const server=service(),first=make(server),other=make(server);t.after(()=>{first.client.dispose();other.client.dispose();});
  const joined=await join(first.client);await first.client.put('draft:C1-L01',value('Privato'));await first.client.sync();
  const archive=await first.client.exportArchive();assert.equal(archive.schema,'cric-review/3');
  assert.ok(!JSON.stringify(archive).includes(joined.resumeCode));assert.ok(!first.storage.dump().includes(joined.resumeCode));assert.ok(!first.storage.dump().includes('session-'));
  await join(other.client);await assert.rejects(other.client.importArchive(archive),/altra persona/);
  const replacement=await first.client.rotateResumeCode();await assert.rejects(other.client.resume(joined.resumeCode),/Codice non valido/);
  await other.client.resume(replacement.resumeCode);assert.equal(other.client.profile.id,joined.profile.id);
});

test('images upload in bounded parts before annotation receipts and reopen on another device',async t=>{
  const server=service(),first=make(server),phone=make(server);t.after(()=>{first.client.dispose();phone.client.dispose();});
  const joined=await join(first.client),bytes=Buffer.concat([Buffer.from('\x89PNG\r\n\x1a\n','binary'),Buffer.alloc(400000,5)]);
  const dataUrl='data:image/png;base64,'+bytes.toString('base64'),ref=await first.client.uploadImage(dataUrl);
  await first.client.put('annotation:one',{type:'annotation',resourceId:'C1-L01',imageRef:ref});
  await first.client.sync();assert.equal(first.client.status().pending,0);
  const completed=server.control.calls.findIndex(call=>call.tail==='blobs'&&call.body.phase==='complete');
  const saved=server.control.calls.findIndex(call=>call.tail==='records'&&call.post);assert.ok(completed>=0&&saved>completed);
  assert.ok(server.control.calls.filter(call=>call.body?.phase==='part').every(call=>call.body.data.length<300000));
  await phone.client.resume(joined.resumeCode);assert.equal(await phone.client.readImage(ref),dataUrl);
  const exported=await phone.client.exportArchive();assert.equal(exported.images[0].dataUrl,dataUrl);
});

test('archive preflight validates every image before any record or image mutation',async t=>{
  const server=service(),{client,storage}=make(server);t.after(()=>client.dispose());const joined=await join(client);
  const bytes=Buffer.from('\x89PNG\r\n\x1a\nsynthetic','binary');
  const hash=[...new Uint8Array(await webcrypto.subtle.digest('SHA-256',bytes))].map(byte=>byte.toString(16).padStart(2,'0')).join('');
  const image={ref:{id:'img-'+hash,sha256:hash,mime:'image/png',size:bytes.length},dataUrl:'data:image/png;base64,'+bytes.toString('base64')};
  const valid={schema:'cric-review/3',profile:joined.profile,records:[{key:'draft:imported',revision:0,value:value('Valid record')}],images:[image]};
  const before=storage.dump();
  assert.deepEqual(await client.validateArchive(valid),{profileId:joined.profile.id,records:1,images:1});
  assert.equal(storage.dump(),before,'preflight must not write data');
  const invalid={...valid,images:[image,{...image,ref:{...image.ref,id:'img-'+'0'.repeat(64),sha256:'0'.repeat(64)}}]};
  await assert.rejects(client.validateArchive(invalid),/impronta|ripetuta/);
  await assert.rejects(client.importArchive(invalid),/impronta|ripetuta/);
  assert.equal(storage.dump(),before,'a later invalid image cannot leave an earlier partial import');
});

test('changing person during an awaited import cannot attribute subsequent records to the new profile',async t=>{
  const server=service(),{client,storage}=make(server);t.after(()=>client.dispose());const alice=await join(client);
  const backup={schema:'cric-review/3',profile:alice.profile,records:[
    {key:'draft:import-first',revision:0,value:value('Alice first')},
    {key:'draft:import-second',revision:0,value:value('Alice second')},
  ]};
  let entered,release;const started=new Promise(resolve=>entered=resolve),wait=new Promise(resolve=>release=resolve);
  const put=client.put.bind(client);client.put=async(...args)=>{const result=await put(...args);if(args[0]==='draft:import-first'){entered();await wait;}return result;};
  const importing=client.importArchive(backup);await started;
  const bob=await client.join({name:'Bob',role:'studente'});release();
  await assert.rejects(importing,/profilo è cambiato/);
  assert.equal((await storage.state(alice.profile.id)).records['draft:import-first'].value.text,'Alice first');
  assert.equal((await storage.state(bob.profile.id)).queue.length,0);assert.deepEqual(client.list(),[]);
  assert.deepEqual(server.rows(bob.profile.id),[]);
});
