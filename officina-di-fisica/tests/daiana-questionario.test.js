import assert from 'node:assert/strict';
import {test} from 'node:test';
import {cleanURL,createReviewStore,validateItems,PREFIX,questionsFor,coverage} from '../preview/daiana/quaderno.js';

class LocalMemory {
  values=new Map(); fail=false;
  get length(){return this.values.size;}
  key(i){return [...this.values.keys()][i]??null;}
  getItem(key){return this.values.get(key)??null;}
  setItem(key,value){if(this.fail)throw new DOMException('Full','QuotaExceededError');this.values.set(key,String(value));}
}
const withMemory=fn=>{const old=globalThis.localStorage;globalThis.localStorage=new LocalMemory();try{return fn(globalThis.localStorage);}finally{globalThis.localStorage=old;}};

test('questionnaire preserves previous feedback, reloads individual answers and distinguishes not tried',()=>withMemory(local=>{
  local.setItem('cric:daiana:feedback:v1','original-notes');
  const store=createReviewStore();store.set('c1:result','independent');store.set('c1:status','done');store.set('c2:status','skipped');
  const reopened=createReviewStore();assert.equal(reopened.get('c1:result'),'independent');assert.equal(local.getItem('cric:daiana:feedback:v1'),'original-notes');
  assert.deepEqual(coverage({steps:[{id:'c1'},{id:'c2'},{id:'c3'}]},reopened),{total:3,completed:['c1'],skipped:['c2'],notFinished:['c3']});
}));

test('different questions from two tabs survive and competing versions of one answer remain exportable',()=>withMemory(()=>{
  const first=createReviewStore(),second=createReviewStore();first.set('c1:observed','A');second.set('c1:ease','4');second.set('c1:observed','B');
  const data=second.exportData();assert.ok(data.items.some(i=>i.key==='c1:ease'&&i.value==='4'));assert.ok(data.items.some(i=>i.key==='c1:observed'&&i.value==='B'));assert.ok(data.items.some(i=>i.key.startsWith('conflict:')&&JSON.parse(i.value).otherAnswer==='A'));
}));

test('refresh or export does not adopt an unseen competing edit; corrupt originals are not overwritten',()=>withMemory(local=>{
  const first=createReviewStore();first.set('c1:observed','A');const second=createReviewStore();second.set('c1:observed','B');
  first.refresh();first.exportData();first.set('c1:observed','A edited from stale field');
  assert.ok(first.exportData().items.some(i=>i.key.startsWith('conflict:')&&JSON.parse(i.value).otherAnswer==='B'));
  local.setItem(PREFIX+'c2:observed','{unreadable');const reopened=createReviewStore();assert.equal(reopened.set('c2:observed','New recoverable text'),false);
  assert.equal(local.getItem(PREFIX+'c2:observed'),'{unreadable');assert.equal(reopened.exportData().items.find(i=>i.key==='c2:observed').value,'New recoverable text');
}));

test('quota failure remains visible and the unsaved value is included in the backup',()=>withMemory(local=>{
  const messages=[],store=createReviewStore((m,e)=>messages.push({m,e}));local.fail=true;assert.equal(store.set('c1:observed','Keep this evidence'),false);
  const data=store.exportData();assert.equal(data.storageAvailable,false);assert.deepEqual(data.unsavedKeys,['c1:observed']);assert.equal(data.items[0].value,'Keep this evidence');assert.ok(messages.some(m=>m.e));
}));

test('import validates the whole answer archive before writing and keeps different existing answers',()=>withMemory(()=>{
  const store=createReviewStore();store.set('c1:ease','2');
  const archive={schema:'cric-review-answers/2',items:[{key:'c1:ease',value:'7',updatedAt:'2026-12-07T10:00:00Z'},{key:'c2:ease',value:'3',updatedAt:'2026-12-07T10:01:00Z'}]};
  assert.equal(store.importData(archive).conflicts,1);assert.equal(store.get('c1:ease'),'2');assert.equal(store.get('c2:ease'),'3');
  assert.throws(()=>store.importData({...archive,items:[{...archive.items[1],key:'c3:ease'},{key:'invalid/key',value:'x',updatedAt:'2026-12-07T10:00:00Z'}]}));assert.equal(store.get('c3:ease'),'');
  assert.throws(()=>validateItems({schema:'cric-review-answers/2',items:[{key:'c1:test',value:{nested:'unsafe'},updatedAt:'2026-12-07T10:00:00Z'}]}));
}));

test('import preserves corrupt originals and mixed successful writes do not hide volatile answers',()=>withMemory(local=>{
  local.setItem(PREFIX+'c1:result','unreadable original');const store=createReviewStore();
  const result=store.importData({schema:'cric-review-answers/2',items:[{key:'c1:result',value:'recoverable answer',updatedAt:'2026-12-07T10:00:00Z'},{key:'c2:result',value:'independent',updatedAt:'2026-12-07T10:00:00Z'}]});
  assert.equal(local.getItem(PREFIX+'c1:result'),'unreadable original');assert.equal(result.storageAvailable,false);assert.equal(store.storageAvailable,false);
  assert.deepEqual(store.exportData().unsavedKeys,['c1:result']);assert.equal(store.get('c2:result'),'independent');
}));

test('navigation evidence strips credentials and private query parameters but keeps the compared variant',()=>{
  assert.equal(cleanURL('https://user:secret@example.com/revisione/index.html?vista=affiancata&_vercel_share=PRIVATE&token=PRIVATE#calcolo'),'https://example.com/revisione/index.html?vista=affiancata#calcolo');
  assert.equal(cleanURL('javascript:alert(1)'), '');assert.equal(cleanURL(''),'');
  assert.equal(cleanURL('https://example.com/#access_token%3DPRIVATE'),'https://example.com/');
  assert.equal(cleanURL('https://example.com/#token/PRIVATE'),'https://example.com/');
  assert.deepEqual(questionsFor({responseSets:{core:[{id:'result'}]}},{responseSet:'core',questions:[{id:'detail'}]}).map(q=>q.id),['result','detail']);
});
