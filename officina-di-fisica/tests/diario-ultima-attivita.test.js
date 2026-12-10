import assert from 'node:assert/strict';
import {latestPosition as latest,story,mountBook} from '../static/js/giornale.js';
process.env.TZ='Europe/Rome';
const T=Date.parse('2026-12-10T08:00:00Z')/1000;
const D='2026-12-10', N='2026-12-11', P='2026-12-09';
const x=(kind,dt=0,day=D)=>Object.freeze({kind,t:T+dt,day});
const rows=[{course:'C2',page:1,entry:{run:'a',index:0,at:T,skill:'C2-L005',title:'Portata',observed:{due:T+21600}}}];
const series=story(rows,T+60);
function clickLatest(){
  const el=()=>({append(){},addEventListener(){},focus(){},getBoundingClientRect(){return {bottom:20,left:0}},offsetWidth:24,clientWidth:260});
  const nodes=new Map();
  const target={querySelector(k){if(!nodes.has(k))nodes.set(k,el());return nodes.get(k)},querySelectorAll(){return []},isConnected:true};
  const doc=globalThis.document;
  globalThis.document={createElement:el,addEventListener(){},removeEventListener(){}};
  try {
    mountBook(target,{rows,now:T+60});
    const selected=()=>Number(target.innerHTML.match(/data-note="(\d+)" aria-pressed="true"/)?.[1]);
    const initial=selected();
    target.querySelector('[data-latest]').onclick();
    return [initial,selected()];
  } finally {globalThis.document=doc}
}
assert.equal(typeof latest,'function','Esportare latestPosition(list)');
let n=0;
function check(list,want){
  Object.freeze(list);
  const v=latest(list);
  assert.deepEqual(v,want,JSON.stringify(list));
  assert.deepEqual(latest(list),v);
  n++;
}
check([],null);
check([x('due',-30),x('due',12),x('due',87000,N)],null);
check(series,{day:D,index:1});
check([x('attempt'),x('due',87200,N),x('activity',-86400,P)],{day:D,index:0});
check([x('due',30),x('activity',10),x('review',1),x('due',20),x('attempt',-86400,P)],{day:D,index:2});
check([x('due'),x('attempt'),x('due')],{day:D,index:1});
check([x('attempt'),x('due')],{day:D,index:0});
check([x('activity',86400,N),x('due',86401,N),x('due',100),x('attempt',20)],{day:N,index:1});
for(const kind of ['assisted','independent','delayed','review','activity','attempt'])
  check([x('attempt',-3600),x('due',90),x(kind,60),x('due',-10)],{day:D,index:1});
const tied=Object.freeze([x('due'),x('review'),x('due'),x('activity'),x('attempt',-1)]);
check(tied,{day:D,index:1});
console.log(n,'casi verificati, compresi parità, giorni, richiami e stabilità.');
assert.deepEqual(clickLatest(),[1,1],'Selezione iniziale e clic devono aprire il tentativo delle 09');
