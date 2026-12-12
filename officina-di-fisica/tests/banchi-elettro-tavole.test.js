import test from 'node:test';
import assert from 'node:assert/strict';
import * as campo from '../static/js/banchi/modelli/campo.js';
import * as circuito from '../static/js/banchi/modelli/circuito.js';
import { defaults, n } from '../static/js/banchi/misure.js';

globalThis.document = { querySelector: () => null };
const { drawing } = await import('../static/js/banchi/tavola.js');
function plate(name, model, input) {
  const p = { ...defaults(model.params), ...input };
  const s = model.solve(p);
  return drawing(name, p, s, 2, 1, name);
}

test('LAB3D-07 · il campo nullo si distingue dalla proiezione nulla di un campo lungo z', () => {
  const mid = plate('campo', campo, {});
  assert.match(mid, /\|E₁\| = 18 N\/C/);
  assert.match(mid, /\|E₂\| = 18 N\/C/);
  assert.match(mid, /\|E\| = 0 N\/C/);
  assert.match(mid, /\+q₁/);
  assert.match(mid, /\+q₂/);
  for (const sz of [-1, 1]) {
    const svg = plate('campo', campo, {sz});
    const ez = 2 * 18 * sz / Math.pow(2, 1.5);
    assert.ok(svg.includes('|E| = ' + n(Math.abs(ez)) + ' N/C'));
    assert.ok(svg.includes('E𝓏 = ' + n(ez) + ' N/C'));
    assert.ok(svg.includes(sz > 0 ? '>⊙</text>' : '>⊗</text>'));
  }
  assert.match(plate('campo', campo, {sx: 1}), /Campo indefinito in P/);
});

test('LAB3D-08 · entrambi i rami alimentati hanno una freccia verso il polo negativo', () => {
  const drawsArrow = (svg, y) => svg.includes('M84 ' + y + ' L120 ' + y);
  const parallel = plate('circuito', circuito, {R1: 12});
  for (const y of [48, 99]) assert.ok(drawsArrow(parallel, y));
  for (const text of ['0,5 A', '2 A']) assert.ok(parallel.includes('>' + text + '</text>'));
  const series = plate('circuito', circuito, {mode: 'Serie'});
  assert.ok(drawsArrow(series, 48));
  assert.ok(!drawsArrow(series, 99));
  const open = plate('circuito', circuito, {U: 0});
  assert.ok(!drawsArrow(open, 48) && !drawsArrow(open, 99));
  assert.equal((open.match(/>0 A<\/text>/g) ?? []).length, 2);
});
