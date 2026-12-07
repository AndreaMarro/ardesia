// CRIC-C2-QVAR-PILOT/1 — Node.js, no dependencies.
const assert = require("node:assert/strict");
const family = "CRIC-C2-QVAR-PILOT", version = 1;
const pairs = [[4,8],[5,9],[6,10],[4,10],[7,11],[6,8]];
const rows = [];
for (const [a,b] of pairs) for (const mode of ["ramo","ingresso"]) {
  const total=a+b, answer=mode==="ramo"?b:total;
  const key=mode==="ramo"?"B":"ingresso";
  const slots=mode==="ramo"?[answer,total,a,total/2]:[answer,total/2,a,b];
  const shift=rows.length%4;
  rows.push({id:[family,version,mode,a,b].join(":"), family, version,
    mode, unit:"mL/s", given:mode==="ramo"?{ingresso:total,A:a}:{A:a,B:b},
    ask:key, answer, choices:slots.slice(shift).concat(slots.slice(0,shift))});
}
const verify = r => {
  const g=r.given, isBranch=r.mode==="ramo";
  assert.ok(isBranch || r.mode==="ingresso");
  const a=g.A, b=isBranch?g.ingresso-a:g.B;
  const expected=isBranch?b:a+b;
  assert.ok([a,b,a+b].every(x=>Number.isInteger(x)&&x>0&&x<=20));
  assert.equal(r.unit,"mL/s");
  assert.equal(r.ask,isBranch?"B":"ingresso");
  assert.equal(r.answer,expected);
  assert.equal(new Set(r.choices).size,4);
  assert.ok(r.choices.every(x=>Number.isInteger(x)&&x>0&&x<=20));
  assert.equal(r.choices.filter(x=>x===expected).length,1);
  assert.equal(r.id,[family,version,r.mode,a,b].join(":"));
};
assert.equal(new Set(rows.map(r=>r.id)).size,rows.length);
for (const r of rows) {
  verify(r);
  assert.throws(()=>verify({...r,answer:r.answer+1}));
  assert.throws(()=>verify({...r,choices:[r.answer,r.answer,4,5]}));
  assert.throws(()=>verify({...r,unit:"L/min"}));
  assert.deepEqual(JSON.parse(JSON.stringify(r)),r);
}
assert.equal(new Set(rows.map(r=>r.choices.indexOf(r.answer))).size,4);
console.log("PASS: "+rows.length+" casi, "+(rows.length*3)+" negativi respinti");
console.log(JSON.stringify(rows,null,2));
