/* Product feedback uses the existing Core cookie. A local queue is not a server receipt. */
const API='/api/v1/review';
const DB_NAME='cric-product-review-v3';
const MAX_RECORD=256*1024,MAX_IMAGE=12*1024*1024;
const clone=value=>value==null?value:JSON.parse(JSON.stringify(value));
const own=(object,key)=>Object.prototype.hasOwnProperty.call(object,key);
const empty=profile=>({profile:clone(profile),records:{},queue:[],conflicts:[]});
const message=error=>error?.message||'Operazione interrotta. Riprova.';
const uuid=()=>globalThis.crypto?.randomUUID?.()||`${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}-${Math.random().toString(36).slice(2)}`;

/** Injectable only for isolated tests. Browser persistence is IndexedDB, scoped by Core user.id. */
function browserStorage(indexedDB=globalThis.indexedDB){
  let connection;
  function db(){
    if(!connection)connection=new Promise((resolve,reject)=>{
      if(!indexedDB){reject(new Error('Il browser non consente il salvataggio locale. Abilita l’archiviazione e riprova.'));return;}
      const request=indexedDB.open(DB_NAME,1);
      request.onupgradeneeded=()=>{
        const database=request.result;
        database.createObjectStore('meta');database.createObjectStore('profiles');
        const images=database.createObjectStore('images',{keyPath:'key'});images.createIndex('owner','owner');
      };
      request.onsuccess=()=>{request.result.onversionchange=()=>request.result.close();resolve(request.result);};
      request.onerror=()=>reject(new Error('Salvataggio locale non disponibile. Esporta il lavoro prima di chiudere.'));
      request.onblocked=()=>reject(new Error('Chiudi le vecchie schede della revisione e riprova il salvataggio.'));
    });
    return connection;
  }
  async function transaction(name,mode,run){
    const database=await db();
    return new Promise((resolve,reject)=>{
      const tx=database.transaction(name,mode);let value,failed=false;
      const fail=error=>{failed=true;reject(error||new Error('Spazio locale esaurito. Esporta il lavoro prima di chiudere.'));};
      tx.oncomplete=()=>{if(!failed)resolve(clone(value));};
      tx.onerror=()=>fail(new Error('Salvataggio locale fallito. Esporta il lavoro prima di chiudere.'));
      tx.onabort=()=>fail(new Error('Salvataggio locale interrotto. Esporta il lavoro prima di chiudere.'));
      try{run(tx.objectStore(name),result=>{value=result;},error=>{try{tx.abort();}catch{}fail(error);});}
      catch(error){try{tx.abort();}catch{}fail(error);}
    });
  }
  return {
    meta:key=>transaction('meta','readonly',(store,done)=>{const r=store.get(key);r.onsuccess=()=>done(r.result??null);}),
    setMeta:(key,value)=>transaction('meta','readwrite',(store,done)=>{store.put(clone(value),key);done(value);}),
    state:id=>transaction('profiles','readonly',(store,done)=>{const r=store.get(id);r.onsuccess=()=>done(r.result??null);}),
    mutate:(id,change)=>transaction('profiles','readwrite',(store,done,fail)=>{
      const r=store.get(id);r.onsuccess=()=>{try{const state=r.result||empty(null);change(state);store.put(state,id);done(state);}catch(error){fail(error);}};
    }),
    images:id=>transaction('images','readonly',(store,done)=>{const r=store.index('owner').getAll(id);r.onsuccess=()=>done(r.result);}),
    image:(id,key)=>transaction('images','readonly',(store,done)=>{const r=store.get(`${id}/${key}`);r.onsuccess=()=>done(r.result??null);}),
    saveImage:(id,value)=>transaction('images','readwrite',(store,done)=>{
      const row={...clone(value),key:`${id}/${value.ref.id}`,owner:id};store.put(row);done(row);
    }),
  };
}

function checkKey(key){
  if(typeof key!=='string'||!key||key.length>240||key!==key.trim()||/[\u0000-\u001f]/.test(key)||key==='__proto__')throw new Error('Identificatore del riscontro non valido.');
}
function checkValue(value){
  if(!value||typeof value!=='object'||Array.isArray(value)||typeof value.type!=='string'||!value.type.trim())throw new Error('Il riscontro deve indicare un tipo.');
  let raw;
  try{raw=JSON.stringify(value,(_key,item)=>{if(typeof item==='number'&&!Number.isFinite(item))throw new Error();return item;});}catch{throw new Error('Il riscontro contiene dati non validi.');}
  if(new TextEncoder().encode(raw).length>MAX_RECORD)throw new Error('Riscontro troppo grande: massimo 256 KiB. Dividilo in più annotazioni.');
  return JSON.parse(raw);
}
function parseImage(dataUrl){
  const match=typeof dataUrl==='string'&&/^data:(image\/(?:png|jpeg|webp));base64,([A-Za-z0-9+/]*={0,2})$/.exec(dataUrl);
  if(!match)throw new Error('Usa un’immagine PNG, JPEG o WebP.');
  let binary;try{binary=atob(match[2]);}catch{throw new Error('Immagine non valida.');}
  if(!binary.length||binary.length>MAX_IMAGE)throw new Error('Immagine troppo grande: massimo 12 MiB.');
  return {mime:match[1],bytes:Uint8Array.from(binary,char=>char.charCodeAt(0))};
}
async function sha256(bytes){
  if(!globalThis.crypto?.subtle)throw new Error('Per salvare le immagini apri la versione HTTPS.');
  return [...new Uint8Array(await globalThis.crypto.subtle.digest('SHA-256',bytes))].map(byte=>byte.toString(16).padStart(2,'0')).join('');
}
function base64(bytes){let text='';for(let i=0;i<bytes.length;i+=8192)text+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(text);}
function imageRefs(value,result=new Map()){
  if(!value||typeof value!=='object')return result;
  if(/^img-[a-f0-9]{64}$/.test(value.id||'')&&value.sha256&&value.mime&&Number.isInteger(value.size))result.set(value.id,clone(value));
  for(const item of Object.values(value))if(item&&typeof item==='object')imageRefs(item,result);
  return result;
}

export function createReviewClient(options={}){
  const storage=options.storage||browserStorage(options.indexedDB);
  const fetcher=options.fetch||globalThis.fetch?.bind(globalThis);
  const subscribers=new Set(),tabId=uuid();
  let profile=null,scope=null,cache=empty(null),images=[],phase='loading',error=null,generation=0;
  let readyPromise,syncPromise,syncIsPull=false,timer,disposed=false,identityChanged=false;
  const volatile=new Map();
  let deviceId=options.deviceId;
  if(!deviceId){try{deviceId=globalThis.localStorage?.getItem('cric:review:device:v3');if(!deviceId){deviceId=uuid();globalThis.localStorage?.setItem('cric:review:device:v3',deviceId);}}catch{deviceId=uuid();}}
  deviceId ||= uuid();
  const channel=options.broadcast===false||typeof globalThis.BroadcastChannel!=='function'?null:new BroadcastChannel('cric-product-review-v3');
  channel?.unref?.();

  const pending=()=>cache.queue.length+images.filter(image=>!image.uploaded).length+volatile.size;
  function status(){return {state:phase,pending:pending(),error,profile:clone(profile),conflicts:cache.conflicts.length,identityChanged};}
  function emit(){const value=status();for(const callback of subscribers){try{callback(clone(value));}catch{/* A presentation callback cannot discard a saved edit. */}}}
  function setState(next,detail=null){phase=next;error=detail;emit();}
  function settled(){return cache.conflicts.length?'conflict':pending()?'syncing':profile?'synced':'guest';}
  function current(id,version){return profile?.id===id&&generation===version;}
  function guardOwner(owner,{allowFrozen=false}={}){
    if(!current(owner.id,owner.generation)||(!allowFrozen&&identityChanged))throw new Error('Il profilo è cambiato durante l’operazione. I dati precedenti non sono stati attribuiti alla nuova persona.');
  }
  function notify(type='records',id=profile?.id){channel?.postMessage({type,id});}
  function rememberState(state,id,version){if(current(id,version)){cache=state;emit();}}
  async function loadLocal(id,version){
    const [saved,pictures]=await Promise.all([storage.state(id),storage.images(id)]);
    if(current(id,version)){cache=saved||empty(profile);images=pictures;emit();}
  }
  async function activate(next,nextScope,{announce=false}={}){
    generation++;profile=clone(next);scope=nextScope||null;cache=empty(profile);images=[];volatile.clear();error=null;identityChanged=false;
    if(profile){
      const id=profile.id,version=generation;
      const saved=await storage.mutate(id,state=>{state.profile=clone(next);});
      rememberState(saved,id,version);images=await storage.images(id);
      await storage.setMeta('active-profile',profile);
    }else await storage.setMeta('active-profile',null);
    phase=profile?'syncing':'guest';emit();if(announce)notify('identity');
  }
  async function api(tail,data,requestScope=scope,expectedProfile=profile?.id){
    if(!fetcher)throw new TypeError('Connessione non disponibile.');
    const init={credentials:'same-origin',cache:'no-store',headers:{Accept:'application/json'}};
    if(expectedProfile&&!['me','join','resume'].includes(tail.split('?')[0]))init.headers['X-Officina-Review']=expectedProfile;
    if(data!==undefined){init.method='POST';init.headers['Content-Type']='application/json';init.headers['X-Astra-Request']='1';if(requestScope)init.headers['X-Officina-Session']=requestScope;init.body=JSON.stringify(data);}
    let response;
    try{response=await fetcher(API+'/'+tail,init);}catch{const failure=new Error('Connessione assente: i dati locali attendono la sincronizzazione.');failure.offline=true;throw failure;}
    let body;try{body=await response.json();}catch{const failure=new Error('Il servizio non ha restituito una ricevuta valida. Il lavoro rimane in attesa.');failure.status=response.status;throw failure;}
    if(!response.ok){const failure=new Error(body.error||'Il servizio non ha confermato il salvataggio.');failure.status=response.status;throw failure;}
    return body;
  }
  function schedule(delay=300){if(disposed||identityChanged)return;clearTimeout(timer);timer=setTimeout(()=>{timer=null;client.sync({pull:false}).catch(()=>{});},delay);timer?.unref?.();}
  async function verify(){
    const version=generation,remote=await api('me');
    if(version!==generation)return false;
    if(remote.profile?.id!==profile?.id){
      if(profile){identityChanged=true;clearTimeout(timer);setState('error','La persona collegata è cambiata. Questa scheda conserva il lavoro precedente: esportalo oppure riprendi il suo codice personale.');}
      else await activate(remote.profile,remote.sessionScope);
      return false;
    }
    scope=remote.sessionScope||null;return true;
  }
  async function readRemote(id,version){
    let cursor=null;const records=[];const seen=new Set();
    do{
      const page=await api('records'+(cursor?'?cursor='+encodeURIComponent(cursor):''),undefined,scope,id);
      if(!Array.isArray(page.records))throw new Error('Archivio remoto non valido.');
      records.push(...page.records);cursor=page.nextCursor||null;
      if(cursor&&seen.has(cursor))throw new Error('Pagina remota ripetuta. Riprova la sincronizzazione.');
      if(cursor)seen.add(cursor);
    }while(cursor&&current(id,version));
    if(!current(id,version))return;
    const saved=await storage.mutate(id,state=>{
      for(const row of records){checkKey(row.key);const previous=state.records[row.key];
        if(!state.queue.some(op=>op.key===row.key)&&(!previous||row.revision>=previous.revision))state.records[row.key]=clone(row);
        if(row.value?.type==='conflict'&&!state.conflicts.includes(row.key))state.conflicts.push(row.key);
      }
    });rememberState(saved,id,version);
  }
  async function uploadPending(id,version,requestScope){
    for(const image of await storage.images(id)){
      if(image.uploaded)continue;if(!current(id,version))return;
      const parsed=parseImage(image.dataUrl),opened=await api('blobs',{phase:'open',...image.ref},requestScope,id);
      if(!opened.complete){
        const received=new Set(opened.parts||[]),size=opened.partSize;
        if(!Number.isInteger(size)||size<=0||size>256*1024)throw new Error('Trasferimento immagini non valido.');
        for(let part=0;part<Math.ceil(parsed.bytes.length/size);part++){
          if(!current(id,version))return;
          if(!received.has(part))await api('blobs',{phase:'part',id:image.ref.id,part,data:base64(parsed.bytes.subarray(part*size,(part+1)*size))},requestScope,id);
        }
        if(!current(id,version))return;
        const completed=await api('blobs',{phase:'complete',id:image.ref.id},requestScope,id);
        if(!completed.complete||completed.ref?.sha256!==image.ref.sha256)throw new Error('Il servizio non ha confermato l’immagine.');
      }
      await storage.saveImage(id,{...image,uploaded:true});
      if(current(id,version)){images=await storage.images(id);emit();}
    }
  }
  async function claim(id,version){
    let claimed=[];const time=Date.now();
    const saved=await storage.mutate(id,state=>{
      for(const op of state.queue){
        if(claimed.length===8)break;
        if(op.dependsOn||op.leaseUntil>time)continue;
        op.sent=true;op.lease=tabId;op.leaseUntil=time+30000;claimed.push(clone(op));
      }
    });rememberState(saved,id,version);return claimed;
  }
  async function acknowledge(id,version,results){
    const saved=await storage.mutate(id,state=>{
      for(const result of results){
        const op=state.queue.find(item=>item.requestId===result.requestId);if(!op)continue;
        if(!['saved','conflict'].includes(result.outcome))throw new Error('Ricevuta del salvataggio non valida.');
        state.queue=state.queue.filter(item=>item.requestId!==op.requestId);
        const revision=result.record?.revision||0;
        for(const waiting of state.queue)if(waiting.dependsOn===op.requestId){waiting.baseRevision=revision;delete waiting.dependsOn;if(result.outcome==='conflict')waiting.forceVariant=true;}
        if(result.outcome==='conflict'){
          if(!result.variant?.key)throw new Error('Manca la variante del conflitto.');
          state.records[result.variant.key]=clone(result.variant);
          if(!state.conflicts.includes(result.variant.key))state.conflicts.push(result.variant.key);
        }
        const waiting=state.queue.filter(item=>item.key===op.key).at(-1);
        if(waiting)state.records[op.key]={key:op.key,revision,value:clone(waiting.value),updatedAt:waiting.updatedAt,pending:true};
        else if(result.record)state.records[op.key]=clone(result.record);
        else delete state.records[op.key];
      }
    });rememberState(saved,id,version);notify('records',id);
  }
  async function synchronize(check=true,pull=true){
    let id=profile?.id,version=generation;
    try{
      if(identityChanged)return status();
      if(check){await verify();if(identityChanged)return status();id=profile?.id;version=generation;}
      if(!id){setState('guest');return status();}
      for(const [key,draft]of [...volatile]){
        if(!current(id,version))return status();
        await client.put(key,draft.record.value,{baseRevision:draft.record.revision});
      }
      await loadLocal(id,version);if(!current(id,version))return status();setState('syncing');
      const requestScope=scope;
      if(pull)await readRemote(id,version);if(!current(id,version))return status();
      await uploadPending(id,version,requestScope);if(!current(id,version))return status();
      for(;;){
        const operations=await claim(id,version);if(!operations.length)break;
        if(!current(id,version))return status();
        const reply=await api('records',{records:operations.map(({key,requestId,baseRevision,value,forceVariant})=>({key,requestId,baseRevision,value,forceVariant:!!forceVariant}))},requestScope,id);
        if(!Array.isArray(reply.results)||reply.results.length!==operations.length)throw new Error('Ricevuta incompleta. I riscontri restano in attesa.');
        await acknowledge(id,version,reply.results);
        if(!current(id,version))return status();
      }
      if(current(id,version)&&!identityChanged){setState(settled(),cache.conflicts.length?'Due dispositivi hanno modificato lo stesso punto. Entrambe le versioni sono conservate.':null);if(pending())schedule(1000);}
    }catch(failure){
      if(id){
        try{const saved=await storage.mutate(id,state=>{for(const op of state.queue)if(op.lease===tabId){op.leaseUntil=0;delete op.lease;}});rememberState(saved,id,version);}catch{/* Keep the in-memory copy exportable. */}
      }
      if((failure.status===401||failure.status===409)&&current(id,version)){
        try{await verify();}catch{/* The original failure remains visible. */}
      }
      if(!identityChanged)setState(failure.offline?'offline':'error',message(failure));
    }
    return status();
  }
  async function prepareArchive(archive){
    await client.ready();
    if(archive?.schema!=='cric-review/3'||!profile||archive.profile?.id!==profile.id)throw new Error('Questa copia appartiene a un’altra persona. Riprendi prima il suo profilo con il codice personale.');
    const owner={id:profile.id,generation};guardOwner(owner);
    if(!Array.isArray(archive.records)||archive.records.length>50000)throw new Error('Archivio dei riscontri non valido.');
    const keys=new Set(),records=[];
    for(const row of archive.records){
      if(!row||typeof row!=='object')throw new Error('Voce del backup non valida.');
      checkKey(row.key);const value=checkValue(row.value);
      if(keys.has(row.key)||!Number.isInteger(row.revision)||row.revision<0||row.revision>2000000000)throw new Error('Revisione del backup non valida o identificativo ripetuto.');
      keys.add(row.key);records.push({key:row.key,revision:row.revision,value});
    }
    const images=archive.images??[];
    if(!Array.isArray(images)||images.length>5000)throw new Error('Archivio delle immagini non valido.');
    const imageKeys=new Set(),pictures=[];let total=0;
    for(const image of images){
      guardOwner(owner);
      const {mime,bytes}=parseImage(image?.dataUrl),sha=await sha256(bytes);guardOwner(owner);
      const ref={id:'img-'+sha,sha256:sha,mime,size:bytes.length};
      if(!image.ref||['id','sha256','mime','size'].some(key=>image.ref[key]!==ref[key])||imageKeys.has(ref.id))throw new Error('L’immagine del backup non corrisponde alla sua impronta o è ripetuta.');
      total+=bytes.length;if(total>64*1024*1024)throw new Error('Il backup supera 64 MiB di immagini per persona.');
      imageKeys.add(ref.id);pictures.push({ref,dataUrl:image.dataUrl});
    }
    guardOwner(owner);return {owner,records,pictures};
  }

  const client={
    get profile(){return clone(profile);},
    ready(){
      if(!readyPromise)readyPromise=(async()=>{
        let cached=null;
        try{cached=await storage.meta('active-profile');}catch(failure){setState('error',message(failure));throw failure;}
        try{const remote=await api('me');await activate(remote.profile,remote.sessionScope);if(profile)await synchronize(false);else setState('guest');}
        catch(failure){
          if(failure.offline&&cached){profile=clone(cached);generation++;await loadLocal(profile.id,generation);setState('offline',message(failure));}
          else{setState(failure.offline?'offline':'error',message(failure));if(!failure.offline)throw failure;}
        }
        return clone(profile);
      })().catch(failure=>{readyPromise=null;throw failure;});
      return readyPromise;
    },
    async join({name,role}){await client.ready();const reply=await api('join',{name,role});await activate(reply.profile,reply.sessionScope,{announce:true});await synchronize(false);return {profile:clone(profile),resumeCode:reply.resumeCode};},
    async resume(code){await client.ready();const reply=await api('resume',{code});await activate(reply.profile,reply.sessionScope,{announce:true});await synchronize(false);return clone(profile);},
    async rotateResumeCode(){await client.ready();if(!profile)throw new Error('Riprendi prima la tua revisione.');const reply=await api('rotate-code',{});scope=reply.sessionScope||scope;profile=clone(reply.profile);await storage.setMeta('active-profile',profile);emit();return {profile:clone(profile),resumeCode:reply.resumeCode};},
    async logout(){await client.ready();if(profile)await api('logout',{});await activate(null,null,{announce:true});setState('guest');},
    get(key){return clone(volatile.get(key)?.record||(own(cache.records,key)?cache.records[key]:null));},
    list(){const records=new Map(Object.entries(cache.records));for(const [key,value]of volatile)records.set(key,value.record);return [...records.values()].map(clone).sort((a,b)=>a.key.localeCompare(b.key));},
    async put(key,value,settings={}){
      await client.ready();if(!profile)throw new Error('Indica chi sei prima di salvare un riscontro.');
      if(settings.expectedOwner)guardOwner(settings.expectedOwner);
      if(identityChanged)throw new Error('La persona collegata è cambiata. Esporta questa scheda o riprendi il suo codice personale.');
      checkKey(key);value=checkValue({...value,deviceId:value?.deviceId||deviceId});
      if(settings.baseRevision!==undefined&&(!Number.isInteger(settings.baseRevision)||settings.baseRevision<0))throw new Error('Revisione del riscontro non valida.');
      const id=profile.id,version=generation,requestId=uuid(),updatedAt=new Date().toISOString();
      volatile.set(key,{requestId,record:{key,revision:client.get(key)?.revision||0,value:clone(value),updatedAt,pending:true}});phase='syncing';error=null;emit();
      try{
        const saved=await storage.mutate(id,state=>{
          const queued=state.queue.find(op=>op.key===key&&!op.sent);
          const prior=state.queue.filter(op=>op.key===key&&op.sent).at(-1);
          const op={key,requestId,value:clone(value),updatedAt,sent:false,leaseUntil:0,
            baseRevision:settings.baseRevision??queued?.baseRevision??state.records[key]?.revision??0};
          if(queued?.dependsOn)op.dependsOn=queued.dependsOn;else if(prior)op.dependsOn=prior.requestId;
          if(settings.forceVariant||queued?.forceVariant)op.forceVariant=true;
          if(queued)state.queue[state.queue.indexOf(queued)]=op;else state.queue.push(op);
          state.records[key]={key,revision:op.baseRevision,value:clone(value),updatedAt,pending:true};
        });
        if(current(id,version)){if(volatile.get(key)?.requestId===requestId)volatile.delete(key);cache=saved;emit();schedule();notify('records',id);}
        return clone(saved.records[key]);
      }catch(failure){setState('error',message(failure));throw failure;}
    },
    subscribe(callback){subscribers.add(callback);callback(status());return()=>subscribers.delete(callback);},
    sync({pull=true}={}){
      if(syncPromise&&pull&&!syncIsPull)return syncPromise.then(()=>client.sync());
      if(!syncPromise){syncIsPull=pull;syncPromise=(async()=>{await client.ready();return synchronize(true,pull);})().finally(()=>{syncPromise=null;syncIsPull=false;});}
      return syncPromise;
    },
    status,
    async uploadImage(dataUrl,settings={}){
      await client.ready();if(!profile)throw new Error('Indica chi sei prima di salvare un’immagine.');
      if(settings.expectedOwner)guardOwner(settings.expectedOwner);
      if(identityChanged)throw new Error('La persona collegata è cambiata. Riprendi il tuo codice personale.');
      const id=profile.id,version=generation,{mime,bytes}=parseImage(dataUrl),sha=await sha256(bytes);
      const ref={id:'img-'+sha,mime,size:bytes.length,sha256:sha};
      const existing=await storage.image(id,ref.id);
      if(!existing)await storage.saveImage(id,{ref,dataUrl,uploaded:false});
      if(current(id,version)){images=await storage.images(id);setState('syncing');schedule();notify('records',id);}
      return clone(ref);
    },
    async readImage(ref,settings={}){
      await client.ready();if(!profile)throw new Error('Riprendi la tua revisione per aprire l’immagine.');
      if(settings.expectedOwner)guardOwner(settings.expectedOwner,{allowFrozen:true});
      if(!ref||!/^img-[a-f0-9]{64}$/.test(ref.id)||ref.id!=='img-'+ref.sha256||!Number.isInteger(ref.size)||ref.size<=0||ref.size>MAX_IMAGE)throw new Error('Riferimento immagine non valido.');
      const id=profile.id,version=generation,local=await storage.image(id,ref.id);
      if(local)return local.dataUrl;
      const requestScope=scope,first=await api('blobs/'+encodeURIComponent(ref.id)+'?part=0',undefined,requestScope,id);
      if(JSON.stringify(first.ref)!==JSON.stringify(ref)&&['id','sha256','mime','size'].some(key=>first.ref?.[key]!==ref[key]))throw new Error('L’immagine non corrisponde al riferimento.');
      const parts=[first],count=Math.ceil(ref.size/first.partSize);
      if(!Number.isInteger(count)||count<=0||count>64)throw new Error('Trasferimento immagine non valido.');
      for(let part=1;part<count;part++){
        if(!current(id,version))throw new Error('La persona collegata è cambiata. Riapri la revisione.');
        parts.push(await api('blobs/'+encodeURIComponent(ref.id)+'?part='+part,undefined,requestScope,id));
      }
      const bytes=new Uint8Array(ref.size);let offset=0;
      for(const part of parts){const binary=atob(part.data),chunk=Uint8Array.from(binary,char=>char.charCodeAt(0));if(offset+chunk.length>bytes.length)throw new Error('Immagine incompleta.');bytes.set(chunk,offset);offset+=chunk.length;}
      if(offset!==ref.size||await sha256(bytes)!==ref.sha256)throw new Error('Immagine incompleta. Riprova.');
      const dataUrl=`data:${ref.mime};base64,${base64(bytes)}`;
      await storage.saveImage(id,{ref,dataUrl,uploaded:true});if(current(id,version))images=await storage.images(id);return dataUrl;
    },
    async exportArchive(){
      await client.ready();if(!profile)throw new Error('Riprendi la revisione da esportare.');
      const owner={id:profile.id,generation},exportedProfile=clone(profile),records=client.list(),refs=imageRefs(records),pictures=[];
      for(const ref of refs.values()){guardOwner(owner,{allowFrozen:true});pictures.push({ref,dataUrl:await client.readImage(ref,{expectedOwner:owner})});}
      guardOwner(owner,{allowFrozen:true});
      return {schema:'cric-review/3',profile:exportedProfile,records,images:pictures,exportedAt:new Date().toISOString(),sourceCommit:options.sourceCommit||null};
    },
    async validateArchive(archive){const value=await prepareArchive(archive);return {profileId:value.owner.id,records:value.records.length,images:value.pictures.length};},
    async importArchive(archive){
      const {owner,records,pictures}=await prepareArchive(archive);
      for(const image of pictures){guardOwner(owner);await client.uploadImage(image.dataUrl,{expectedOwner:owner});guardOwner(owner);}
      let imported=0;
      for(const row of records){guardOwner(owner);const existing=client.get(row.key);if(existing&&JSON.stringify(existing.value)===JSON.stringify(row.value))continue;await client.put(row.key,row.value,{baseRevision:row.revision,expectedOwner:owner});guardOwner(owner);imported++;}
      return {imported};
    },
    dispose(){disposed=true;clearTimeout(timer);channel?.close();subscribers.clear();globalThis.removeEventListener?.('online',onOnline);globalThis.removeEventListener?.('focus',onOnline);},
  };
  function onOnline(){if(readyPromise&&!disposed)client.sync().catch(()=>{});}
  globalThis.addEventListener?.('online',onOnline);globalThis.addEventListener?.('focus',onOnline);
  if(channel)channel.onmessage=async({data})=>{
    if(disposed||!readyPromise)return;
    if(data?.type==='identity'){
      if(syncPromise)syncPromise.finally(()=>client.sync({pull:false}).catch(()=>{}));
      else client.sync({pull:false}).catch(()=>{});
      return;
    }
    if(data?.id===profile?.id){try{await loadLocal(profile.id,generation);if(!syncPromise&&!identityChanged)setState(settled());if(pending())schedule();}catch(failure){setState('error',message(failure));}}
  };
  return client;
}
