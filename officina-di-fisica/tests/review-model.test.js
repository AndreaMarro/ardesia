import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {flattenCatalog,expandCorpus,progressIndex,filterItems,coverage,reviewURL,validateDossier,htmlDossier} from '../preview/daiana/review-model.js';
const catalog=JSON.parse(await readFile(new URL('../preview/daiana/catalogo.json',import.meta.url)));
const corpus=JSON.parse(await readFile(new URL('../preview/corpus/catalog.json',import.meta.url)));
const base=flattenCatalog(catalog),descriptor=base.find(item=>item.children?.format==='cric-corpus-index-v1');
const items=flattenCatalog(catalog,expandCorpus(corpus.records,descriptor));
const record=(key,value)=>({key,value,revision:1,updatedAt:'2026-12-07T10:00:00Z'});

test('complete inventory retains every native and draft leaf, with quick item deduplicated',()=>{
  assert.equal(items.filter(item=>item.id.startsWith('native:')).length,985);
  assert.equal(items.filter(item=>item.id.startsWith('corpus:')&&item.id!=='corpus:all').length,4913);
  assert.equal(new Set(items.map(item=>item.id)).size,items.length);
  assert.equal(items.filter(item=>item.quick).length,20);
  assert.ok(items.some(item=>item.availability==='idea'));
});
test('C6 filter includes reused C1-C5 resources without duplicate completion',()=>{
  const c6=filterItems(items,{course:'C6'});
  assert.equal(c6.filter(item=>item.id.startsWith('native:')).length,985);
  assert.equal(new Set(c6.map(item=>item.id)).size,c6.length);
});
test('opening a parent and requesting a PDF never marks child seen or tried',()=>{
  const rows=[record('parent',{type:'progress',resourceId:'route:course-C1',sourceCommit:'v3',openedAt:'now'}),record('request',{type:'review-event',resourceId:'native:C1-L001',sourceCommit:'v3',action:'open-requested',at:'now'})];
  const p=progressIndex(rows,'v3');
  assert.equal(p.get('route:course-C1').opened,true);
  assert.equal(p.get('route:course-C1').seen,false);
  assert.equal(p.get('native:C1-L001').seen,false);
  assert.equal(p.get('native:C1-L001').opened,false);
  assert.equal(coverage(items,p).tried,0);
});
test('explicit undo and deferred clearing override stale aggregate; earlier version stays separate',()=>{
  const context={resourceId:'native:C1-L001',sourceCommit:'v3'};
  const p=progressIndex([
    record('progress',{...context,type:'progress',seenAt:'old',triedAt:'old',deferred:{kind:'later'}}),
    record('event:a',{...context,type:'review-event',action:'seen',confirmed:true,at:'2026-12-07T10:00:00Z'}),
    record('event:b',{...context,type:'review-event',action:'seen',confirmed:false,at:'2026-12-07T10:01:00Z'}),
    record('event:c',{...context,type:'review-event',action:'deferred',deferred:null,at:'2026-12-07T10:02:00Z'}),
    record('feedback',{...context,sourceCommit:'v2',type:'feedback',text:'Old observation'}),
    record('draft',{...context,type:'feedback-draft',text:'Not submitted'})
  ],'v3');
  assert.deepEqual(p.get(context.resourceId),{opened:false,seen:false,tried:true,deferred:null,commented:0,previous:true});
});
test('only confirmed feedback and saved annotations count; empty or conflicting drafts do not',()=>{
  const id='native:C1-L001';
  const p=progressIndex(['feedback','annotation','feedback-draft','annotation-draft','conflict'].map((type,i)=>record(String(i),{type,resourceId:id,sourceCommit:'v3'})),'v3');
  assert.equal(p.get(id).commented,2);
  assert.equal(filterItems(items,{state:'commented'},p).length,1);
});
test('review links keep exact native hash, strip share secrets and never grant author access',()=>{
  const item={id:'native:C1-L001',url:'/?_vercel_share=private#materiale/C1-L001/C1',availability:'available'};
  assert.equal(reviewURL(item),'/?cric_review_item=native%3AC1-L001#materiale/C1-L001/C1');
  assert.equal(reviewURL({...item,url:'/download/C6/simulazioni',navigation:'contained'}),'/download/C6/simulazioni');
  assert.equal(reviewURL({...item,url:'https://elsewhere.invalid/'}),null);
  assert.equal(reviewURL({...item,access:'author-only'}),null);
  assert.equal(reviewURL({...item,availability:'idea'}),null);
});
test('backup cannot silently move another person or old annotations into current identity',()=>{
  const data={schema:'cric-review/3',profile:{id:'person-a'},records:[]};
  assert.equal(validateDossier(data,{id:'person-a'}),data);
  assert.throws(()=>validateDossier(data,{id:'person-b'}),/altro profilo/);
  assert.throws(()=>validateDossier({...data,annotations:{storageScope:'person-b'}},{id:'person-a'}),/altro profilo/);
  assert.throws(()=>validateDossier({schema:'cric-review-dossier/2'},{id:'person-a'}),/precedenti/);
});
test('readable dossier escapes all input, separates previous versions and includes conflicting copy',()=>{
  const data={schema:'cric-review/3',profile:{id:'a',name:'<script>unsafe</script>',role:'Tutor'},sourceCommit:'v3',records:[record('feedback:1',{type:'feedback',resourceId:'native:C1-L001',sourceCommit:'v2',text:'<img src=x onerror=alert(1)>',proposal:'Un esempio'}),record('conflict:1',{type:'conflict',originalType:'feedback-draft',resourceId:'native:C1-L001',sourceCommit:'v3',text:'Copia concorrente da conservare'})]};
  const html=htmlDossier(data,items.slice(0,4));
  assert.ok(html.includes('&lt;script&gt;unsafe&lt;/script&gt;'));
  assert.equal(html.includes('<script>'),false);
  assert.ok(html.includes('&lt;img src=x onerror=alert(1)&gt;'));
  assert.ok(html.includes('Copia concorrente da conservare'));
  assert.ok(html.includes('versione v2'));
  assert.equal(html.includes('resumeCode'),false);
});
