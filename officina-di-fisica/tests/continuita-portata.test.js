import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
const base=fileURLToPath(new URL('../',import.meta.url));
const moduleAt=p=>import(pathToFileURL(resolve(base,'static/js/banchi/voci',p)));
const [{esperienza},{experiments},json]=await Promise.all([moduleAt('esperimento.js'),moduleAt('modelli/C2.js'),readFile(resolve(base,'content/esperienze-C2.json'),'utf8')]);
const rows=JSON.parse(json);
import {createHash} from 'node:crypto';
const digest=v=>createHash('sha256').update(JSON.stringify(v,(_k,x)=>typeof x==='number'?Number(x.toFixed(8)):x)).digest('hex');
const series=[];
for(const it of ['01','02','03']){
  const row=rows.find(a=>a.id==='SIM-C2-L009-'+it),app=await esperienza(row);
  for(let x=1;x<=8;x++)series.push([row.id,x,app.model.solve({x}),app.elements(x,2)]);
}
// Confronto con la geometria di #399 a 7c12dd89b, 3 attività per 8 stati.
assert.equal(digest(series),'33912cb1b8f146b3577c878c040f29970ab43e513e5e459153bacf6bd32e9de6','La geometria o le leggi di L009 sono cambiate');
const near=(v,w)=>Number.isFinite(v)&&Math.abs(v-w)<1e-9;
let missing=0,states=0,frames=0;
for(let j=1;j<=5;j++){
  const id='SIM-C2-L005-0'+j,row=rows.find(r=>r.id===id),app=await esperienza(row);
  const {min,max,step}=row.control;
  for(let x=min;x<=max;x+=step){
    const {y}=app.model.solve({x});
    assert(near(y,[null,4*x,4*x/5,24/x,x/2,12-x][j]),'Legge errata '+id+' x='+x);
    states++;
    if(j===1||j===4){
      for(let k=0;k<5;k++){
        const t=k*app.clock.duration(x,y)/4,expected=j===1?x*t:3*x*t/4;
        const last=app.model.readings({x},{x,y},t).at(-1);
        assert(near(t,k*(j===1?6:5)/4)&&near(app.clock.signal(x,t,y),expected)&&near(last[1],expected)&&last[2]==='cm','Segnale errato '+id+' x='+x+' t='+t);
        frames++;
      }
    }
    if(j!==5)continue;
    const setup=experiments[id].apparatus(x,y);
    assert(near(setup.alto,x/12)&&near(setup.basso,(12-x)/12));
    const arrows=app.elements(x,2).filter(e=>e.kind==='arrow');
    const length=e=>e.b[0]-e.a[0];
    assert(arrows.every(e=>length(e)>0&&near(e.a[1],e.b[1])&&near(e.a[2],e.b[2])));
    const branch=(z,q)=>{
      const v=arrows.filter(e=>near(e.a[2],z));
      assert.equal(v.length,q===0?0:1);
      const len=v.length?length(v[0]):0;
      assert(near(len,1.1*q/12));return len;
    };
    const sum=branch(-.9,x)+branch(.9,12-x);
    const incoming=arrows.filter(e=>near(e.a[2],0));
    if(!incoming.length)missing++;
    assert.equal(arrows.length,incoming.length+Number(x!==0)+Number(x!==12));
    assert.equal(setup.ingresso,1,'Manca ingresso normalizzato in '+id);
    assert.equal(incoming.length,1,'Serve un solo vettore in ingresso a x='+x);
    const a=incoming[0];
    assert(a.a[0]<-1.62&&a.b[0]<=-1.62&&near(length(a),1.1)&&near(length(a),sum),'Scala/verso errati a x='+x);
  }
}
assert.equal(states,68);assert.equal(frames,130);assert.equal(missing,0);
console.log(JSON.stringify({stati:states,campioni:frames,ingressiAssenti:missing,statiL009Invariati:series.length}));
