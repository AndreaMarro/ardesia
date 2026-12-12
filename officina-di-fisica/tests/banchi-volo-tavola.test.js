import test from 'node:test';
import assert from 'node:assert/strict';
import * as volo from '../static/js/banchi/modelli/volo.js';
import { n } from '../static/js/banchi/misure.js';

globalThis.document = { querySelector: () => null };
const { drawing } = await import('../static/js/banchi/tavola.js');
function plate(p, s, t) {
  return drawing('volo', p, s, t, 2, 'Moto parabolico', 'top', volo);
}

test('LAB3D-02 · la posizione lungo il piano di volo ha la stessa scala della quota', () => {
  for (const azimuth of [-65, 15]) {
    const p = { speed: 4, elevation: 50, azimuth };
    const s = volo.solve(p);
    assert.equal(volo.sample(s, s.duration / 2).vy, 0);
    assert.equal(volo.sample(s, s.duration).y, 0);
    const origin = plate(p, s, 0).match(/<circle cx="([^"]+)" cy="([^"]+)"/);
    const left = Number(origin[1]), ground = Number(origin[2]);
    for (const t of [0, s.duration / 2, s.duration]) {
      const svg = plate(p, s, t);
      const q = volo.sample(s, t);
      const d = Math.hypot(q.x, q.z);
      assert.ok(svg.includes('d = ' + n(d) + ' m e y = ' + n(q.y) + ' m'));
      const ball = svg.match(/<circle cx="([^"]+)" cy="([^"]+)"/);
      const xTick = svg.match(/<text x="([^"]+)" y="[^"]+" text-anchor="middle">([^<]+)<\/text>/);
      const yTick = svg.match(/<text x="[^"]+" y="([^"]+)" text-anchor="end">([^<]+)<\/text>/);
      const mx = Number(xTick[2].replace(',', '.'));
      const my = Number(yTick[2].replace(',', '.'));
      const scale = (Number(xTick[1]) - left) / mx;
      assert.ok(Math.abs((ground - (Number(yTick[1]) - 4)) / my - scale) < 1e-8);
      assert.ok(Math.abs((Number(ball[1]) - left) / scale - d) < 1e-8);
      assert.ok(Math.abs((ground - Number(ball[2])) / scale - q.y) < 1e-8);
      assert.ok(Math.abs(q.x - d * Math.cos(azimuth * Math.PI / 180)) < 1e-8);
      assert.ok(Math.abs(q.z - d * Math.sin(azimuth * Math.PI / 180)) < 1e-8);
    }
  }
});

test('LAB3D-02 · lancio radente e verticale conservano tacche e posizioni finite', () => {
  for (const elevation of [0, 90]) {
    const p = { speed: 4, elevation, azimuth: 30 };
    const s = volo.solve(p);
    const svg = plate(p, s, s.duration / 2);
    assert.doesNotMatch(svg, /NaN|Infinity|undefined/);
    assert.ok(svg.includes('d = 0 m'));
    assert.ok(svg.includes('text-anchor="middle"'));
    assert.ok(svg.includes('text-anchor="end"'));
  }
});
