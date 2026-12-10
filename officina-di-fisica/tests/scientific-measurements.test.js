import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { esperienza } from '../static/js/banchi/voci/esperimento.js';

// Expected values here come from hand calculations, independently of the installed laws.
const exercises = [
  ['C4-L09-02', [6, 6 * 0.9962]],
  ['C5-L01-01', [-4, 4 * 0.9239]],
  ['C5-L02-03', [-3, 3 * 1.4142 / 2]],
  ['C5-L03-02', [0, 4 * 0.1564]],
  ['C5-L07-02', [12.5, 25 * 1.4142 / 2]],
  ['C5-L08-02', [8, 16 * 1.4142 / 2]],
  ['C5-L09-02', [19.47, 28.13]],
];

for (const [id, handAnswers] of exercises) {
  test(`${id} offers a hand-calculation aid on both graded exercises`, async () => {
    const data = new URL(`../content/esperienze-${id.slice(0, 2)}.json`, import.meta.url);
    const record = JSON.parse(readFileSync(data)).find((item) => item.id === `SIM-${id}`);
    const activity = await esperienza(record);
    for (const [i, task] of activity.record.assessment.entries()) {
      assert.ok(task.manualAid?.length > 25);
      assert.ok(Math.abs(task.value - handAnswers[i]) <= Math.max(0.0001, Math.abs(task.value) * 0.005));
    }
  });
}
