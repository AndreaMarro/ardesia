import assert from 'node:assert/strict';
import { story, dayId, firstRecall, recallPosition } from '../static/js/giornale.js';
const when = Date.parse('2026-12-07T23:30:00Z') / 1000;
const row={course:'C1',page:2,entry:{skill:'C1-L01',run:'a',at:when,index:0,title:'Temperatura',observed:{assistedCorrectAt:when+1000,transferAt:when+86400,due:when+4*86400}}};
const t=story([row,row],when+86400);
assert.equal(dayId(when),'2026-12-08');
assert.deepEqual(t.map(x=>x.kind),['attempt','assisted','independent','due']);
assert.equal(t.at(-1).planned,true);
assert.equal(t[0].page,2);
row.entry.observed.delayedAt=when+4*86400;
assert.deepEqual(story([row],when+5*86400).map(x=>x.kind),['attempt','assisted','independent','delayed']);
assert.deepEqual(story([],when),[]);
console.log('Cronologia verificata, inclusi fuso orario, duplicati, pagina e richiamo');
const other={...row,entry:{...row.entry,run:'b'}};
const series=story([row,other],when+5*86400);
assert.equal(series.filter(x=>x.kind==='attempt').length,2);
assert.equal(series.filter(x=>x.kind==='independent').length,1);
assert.equal(story([{entry:{at:when,activity:true,run:'fresh'}}],when)[0].kind,'activity');

for(const {rows,expected} of [
  {
    "rows": [],
    "expected": -1
  },
  {
    "rows": [
      {
        "kind": "attempt",
        "t": 1796083200,
        "day": "2026-12-01"
      },
      {
        "kind": "assisted",
        "t": 1796169600,
        "day": "2026-12-02"
      },
      {
        "kind": "independent",
        "t": 1796256000,
        "day": "2026-12-03"
      },
      {
        "kind": "delayed",
        "t": 1796342400,
        "day": "2026-12-04"
      }
    ],
    "expected": -1
  },
  {
    "rows": [
      {
        "kind": "attempt",
        "t": 1796083200,
        "day": "2026-12-01"
      },
      {
        "kind": "due",
        "t": 1796860800,
        "day": "2026-12-10"
      }
    ],
    "expected": 1
  },
  {
    "rows": [
      {
        "kind": "attempt",
        "t": 1796083200,
        "day": "2026-12-01"
      },
      {
        "kind": "due",
        "t": 1796688000,
        "day": "2026-12-08"
      },
      {
        "kind": "due",
        "t": 1796860800,
        "day": "2026-12-10"
      }
    ],
    "expected": 1
  },
  {
    "rows": [
      {
        "kind": "independent",
        "t": 1796688000,
        "day": "2026-12-08"
      },
      {
        "kind": "due",
        "t": 1796688000,
        "day": "2026-12-08"
      }
    ],
    "expected": 1
  },
  {
    "rows": [
      {
        "kind": "due",
        "t": null,
        "day": "2026-12-08"
      },
      {
        "kind": "due",
        "t": 1796860800,
        "day": "2026-12-10"
      }
    ],
    "expected": 1
  },
  {
    "rows": [
      {
        "kind": "due",
        "t": 1796688000,
        "day": "   "
      },
      {
        "kind": "due",
        "t": 1796860800,
        "day": "2026-12-10"
      }
    ],
    "expected": 1
  },
  {
    "rows": [
      {
        "kind": "attempt",
        "t": 1796688000,
        "day": "2026-12-08"
      },
      {
        "kind": "due",
        "t": 1796688060,
        "day": "2026-12-08"
      },
      {
        "kind": "attempt",
        "t": 1796688120,
        "day": "2026-12-08"
      }
    ],
    "expected": 1
  }
]){
  assert.equal(firstRecall(rows),expected);
  if(expected>=0){
    const {day,ix}=recallPosition(rows,expected);
    assert.equal(rows.filter(x=>x.day===day).sort((a,b)=>b.t-a.t)[ix],rows[expected]);
  }
}
