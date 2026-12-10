import assert from 'node:assert/strict';
import test from 'node:test';
import { experiments } from '../static/js/banchi/voci/modelli/C2.js';
import { fluidi } from '../static/js/banchi/voci/apparati/fluidi.js';
import { colore, tavolo } from '../static/js/banchi/voci/geometria.js';

function render(draw, state) {
  const elements = [];
  const b = {
    rod: (a, end, r, c, group, alpha, r2, openEnded) =>
      elements.push({ kind: 'rod', a, b: end, r, c, alpha, r2, openEnded }),
    box: (p, size, c, alpha) => elements.push({ kind: 'box', p, size, c, alpha }),
    arrow: (a, end, c) => elements.push({ kind: 'arrow', a, b: end, c }),
    ball: () => {},
    label: () => {},
    line: () => {},
    ring: () => {},
  };
  draw(b, state);
  return elements;
}

test('Pitot liquid column stays inside its containing tube over the whole grid', () => {
  const law = experiments['SIM-C2-L006-02'];
  for (let i = 0; i <= 20; i++) {
    const x = i / 4;
    const elements = render(fluidi.condotto, law.apparatus(x, law.measure(x)));
    const glass = elements.find((e) => e.kind === 'rod' && e.r === 0.09 && e.a[0] === 1.4);
    const liquid = elements.find((e) => e.kind === 'rod' && e.r === 0.062 && e.a[0] === 1.4);
    assert.ok(glass && liquid, `missing Pitot rods at ${x}`);
    assert.ok(liquid.b[1] <= glass.b[1], `column escapes at ${x}`);
  }
});

test('Couette velocity arrows point with the moving plate and their cones clear it', () => {
  for (const [id, values] of [
    ['SIM-C2-L007-03', [0.1, 2]],
    ['SIM-C2-L007-04', [1, 8]],
  ]) {
    const law = experiments[id];
    for (const x of values) {
      const elements = render(fluidi.strati, law.apparatus(x, law.measure(x)));
      const plate = elements.find((e) => e.kind === 'box' && e.c === colore.ocra);
      assert.ok(plate);
      const plateFront = plate.p[2] + plate.size[2] / 2;
      const arrows = elements.filter((e) => e.kind === 'arrow' && e.c === colore.verde);
      assert.ok(arrows.length > 0);
      for (const arrow of arrows) {
        assert.ok(arrow.b[0] >= arrow.a[0], `${id} reverses flow direction`);
        assert.ok(arrow.b[2] - 0.0812 > plateFront, `${id} arrow cone enters opaque plate`);
      }
    }
  }
});

test('Poiseuille comparison uses one scale: speed ratio 8 and flow ratio 32', () => {
  const law = experiments['SIM-C2-L008-02'];
  assert.deepEqual([1, 2, 3, 4].map((x) => law.measure(x)), [16, 0.5, 0.5, 2]);
  const speeds = {};
  const areas = {};
  for (const x of [1, 3]) {
    const elements = render(fluidi.condotto, law.apparatus(x, law.measure(x)));
    const arrow = elements.find((e) => e.kind === 'arrow' && e.c === colore.verde);
    assert.ok(arrow);
    speeds[x] = arrow.b[0] - arrow.a[0];
    areas[x] = law.apparatus(x, law.measure(x)).r1 ** 2;
  }
  assert.ok(Math.abs(speeds[1] / speeds[3] - 8) < 1e-12);
  assert.ok(Math.abs((areas[1] * speeds[1]) / (areas[3] * speeds[3]) - 32) < 1e-12);
});

test('SIM-C2-L005-05 bifurcation law remains unchanged', () => {
  const law = experiments['SIM-C2-L005-05'];
  assert.equal(law.measure(5), 7);
  assert.deepEqual(law.apparatus(5, 7), { ingresso: 1, alto: 5 / 12, basso: 7 / 12 });
});


test('Couette samples the no-slip wall and every velocity cone clears both opaque plates', () => {
  const inputs = [
    ['SIM-C2-L001-02', Array.from({ length: 9 }, (_, i) => i)],
    ['SIM-C2-L007-03', Array.from({ length: 20 }, (_, i) => (i + 1) / 10)],
    ['SIM-C2-L007-04', Array.from({ length: 8 }, (_, i) => i + 1)],
  ];
  for (const [id, values] of inputs) {
    const law = experiments[id];
    for (const x of values) {
      const state = law.apparatus(x, law.measure(x));
      const board = tavolo(2);
      fluidi.strati(board, state);
      const boxes = board.elementi.filter(e => e.kind === 'box' && e.alpha === 1);
      const top = boxes.find(e => e.c === colore.ocra && e.size[1] === 0.14);
      const bottom = boxes.find(e => e.c === colore.metallo && e.size[1] === 0.16);
      assert.ok(top && bottom);
      const arrows = board.elementi.filter(e => e.kind === 'arrow' && e.c === colore.verde);
      assert.equal(arrows.length, state.velocita === 0 ? 0 : 5);
      for (const [i, arrow] of arrows.entries()) {
        const fraction = (i + 1) / 5;
        assert.ok(Math.abs((arrow.b[0] - arrow.a[0]) - 1.8 * state.velocita * fraction) < 1e-12);
        assert.equal(arrow.a[1], arrow.b[1]);
        assert.equal(arrow.a[2], arrow.b[2]);
        for (const plate of [top, bottom]) {
          const front = plate.p[2] + plate.size[2] / 2;
          assert.ok(Math.min(arrow.a[2], arrow.b[2]) - 0.0812 > front);
        }
      }
      if (arrows.length) assert.ok(Math.abs(arrows.at(-1).b[1] - (top.p[1] - top.size[1] / 2)) < 1e-12);
    }
  }
});
test('actual Pitot glass geometry is invariant while dynamic head follows speed squared',()=>{
  const law=experiments['SIM-C2-L006-02'];
  const top=new Set();
  for(let i=0;i<=20;i++){
    const x=i/4,b=tavolo(2);fluidi.condotto(b,law.apparatus(x,law.measure(x)));
    const glass=b.elementi.filter(e=>e.kind==='rod'&&e.r===0.09);
    assert.equal(glass.length,2);
    glass.forEach(e=>top.add(e.b[1]));
    const columns=b.elementi.filter(e=>e.kind==='rod'&&e.r===0.062);
    assert.equal(columns.length,2);
    const left=columns.find(e=>e.a[0]===-1.4),right=columns.find(e=>e.a[0]===1.4);
    assert.ok(Math.abs(right.b[1]-left.b[1]-0.45*(x/4)**2)<1e-12);
    assert.ok(right.b[1]+0.12<glass.find(e=>e.a[0]===1.4).b[1]);
  }
  assert.equal(top.size,1);
});
