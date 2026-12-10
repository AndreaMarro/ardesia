import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { Box2, OrthographicCamera, Vector2, Vector3 } from '../static/vendor/three-r180/three.module.min.js';
import { posizionaEtichetta } from '../static/js/banchi/etichette.js';
import { esperienza } from '../static/js/banchi/voci/esperimento.js';

// Native canvas sizes at 320 px, iPad portrait and desktop. Texture widths are
// the browser's measurements with the bank renderer's 600 42px Arial font.
const canvasSizes = [[294, 340], [478.84375, 470], [837.921875, 450]];
const textureWidth = { Sonda: 161, Superficie: 236, Δh: 88, 'A₁': 75, '4 A₁': 110 };
const records = JSON.parse(await readFile(new URL('../content/esperienze-C2.json', import.meta.url), 'utf8'));
const ids = ['SIM-C2-L001-05', 'SIM-C2-L002-01', 'SIM-C2-L002-02', 'SIM-C2-L002-04', 'SIM-C2-L003-01'];

for (const id of ids) {
  test(`${id}: captions leave the probes, level references and force arrows visible`, async () => {
    const record = records.find(r => r.id === id);
    const { scene, elements } = await esperienza(record);
    for (const [width, height] of canvasSizes) {
      const aspect = width / height;
      const span = Math.max(scene.spec.height, scene.spec.width / aspect);
      const pixels = height / span;
      const camera = new OrthographicCamera(-span * aspect / 2, span * aspect / 2, span / 2, -span / 2, .05, 100);
      const target = new Vector3(...scene.spec.target);
      camera.position.copy(target).addScaledVector(new Vector3(...scene.spec.eye).normalize(), 14);
      camera.lookAt(target);
      camera.updateMatrixWorld();
      function project(point) {
        const p = new Vector3(...point).project(camera);
        return new Vector2((1 + p.x) * width / 2, (1 - p.y) * height / 2);
      }
      const { min, max, step } = record.control;
      for (let i = 0; i <= Math.round((max - min) / step); i++) {
        const value = min + i * step;
        const drawing = elements(value, 1);
        const occupied = [];
        const tags = drawing.filter(e => e.kind === 'label').map(label => {
          const h = Math.max(20, .33 * pixels);
          const p = project(label.p);
          const box = posizionaEtichetta(p.x, p.y, h * textureWidth[label.text] / 68, h, width, height, occupied);
          return new Box2().setFromCenterAndSize(new Vector2(box.x, box.y), new Vector2(box.w, box.h));
        });
        for (const e of drawing) {
          let points, radius = 0;
          if (e.kind === 'ball') { points = [e.p]; radius = e.r; }
          else if (e.kind === 'arrow') { points = [e.a, e.b]; radius = .0812; }
          else if (e.kind === 'line' && e.dash) points = e.points;
          else continue;
          const bounds = new Box2().setFromPoints(points.map(project)).expandByScalar(radius * pixels);
          assert.ok(tags.every(tag => !tag.intersectsBox(bounds)), `${width}px, control ${value}, ${e.kind}`);
        }
      }
    }
  });
}
