import test from 'node:test';
import assert from 'node:assert/strict';
import { defaults, inRange } from '../static/js/banchi/misure.js';
import * as water from '../static/js/banchi/modelli/stevino.js';
import * as pipe from '../static/js/banchi/modelli/tubo.js';
globalThis.document ??= { querySelector: () => null };
const { drawing, disegnoPasso } = await import('../static/js/banchi/tavola.js');
const near = (a, b) => assert.ok(Math.abs(a-b) < 1e-10, a+' ≠ '+b);
const circles = svg => Array.from(svg.matchAll(/<circle cx="([^"]+)" cy="([^"]+)"/g), m => m.slice(1).map(Number));

test('Stevino · B scorre lungo la stessa isobara e la quota parte dalla superficie', () => {
  for (const h of [0, .05, 1.2, 1.95, 2]) {
    const expected = 100 + 9.81*h;
    let previous;
    for (const gap of [.4, .8, 1.5, 2]) {
      const p={...defaults(water.params),h,gap}, s=water.solve(p);
      assert.ok(inRange(water.params,p)); near(s.B.x-s.A.x,gap);
      near(s.A.depth,h); near(s.B.depth,h); near(s.absolute,expected); near(s.pressureB,expected);
      const [a,b]=circles(drawing('stevino',p,s,0,1,'Stevino'));
      near(b[1],a[1]); near(b[1],39+59*h); near(b[0]-a[0],59*gap);
      if(previous) assert.ok(b[0]>previous); previous=b[0];
    }
  }
});

test('Poiseuille · la sonda sul diametro misura la simmetria e i raggi selezionabili danno il sedicesimo', () => {
  const p={...defaults(pipe.params),r:1.6}, s=pipe.solve(p), half={...p,r:.8};
  assert.ok(inRange(pipe.params,p)); assert.ok(inRange(pipe.params,half));
  near(pipe.solve(half).Q/s.Q,1/16);
  for(const probe of [-1,-.5,0,.5,1]) {
    const q={...p,probe};
    assert.ok(inRange(pipe.params,q));
    const graph=pipe.graphs(q,s)[0];near(graph.at,probe*q.r);
    const plate=drawing('tubo',q,s,0,1,'Capillare','side',pipe);
    const [x,y]=circles(plate).at(-1);near(y,98-17*q.r*probe);near(x,58);
    near(pipe.velocity(s,probe),pipe.velocity(s,-probe));
    if(Math.abs(probe)===1) near(pipe.velocity(s,probe),0);
    const radial=disegnoPasso('tubo',1,q,s,0,{},'Velocità',pipe);
    near(circles(radial)[0][0],42+209*Math.abs(probe));
  }
});
