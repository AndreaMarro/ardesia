import test from 'node:test';
import assert from 'node:assert/strict';
import { resolveStudyNavigation, studyContext, withStudyContext } from '../multidiscipline/static/js/risorse-contesto.js';

const value = {
  schema: 'cric.resource-case/1',
  resource: { id: 'LAB3D-04', version: 1, sha256: 'a'.repeat(64) },
  model: { id: 'tubo', sha256: 'b'.repeat(64) },
  parameters: { mode: 'pressure', r: 2.2, probe: .5, mu: 4, length: 20, dp: 80, flow: 1 },
  time: .1, view: 'diagram',
};
const collection = 'condivisione/abcdefghijklmnopqrstuvwx';
const token = Buffer.from(JSON.stringify(value)).toString('base64url');
const context = { caseToken: token, collection };

test('study links carry public model conditions and the collection, never notebook fields', () => {
  const clean = studyContext({ ...value, note: 'PRIVATE NOTE', user: 'private@example.test' }, collection);
  const route = withStudyContext('materiale/C2-L007/C2', clean);
  const params = new URLSearchParams(route.split('?')[1]);
  assert.equal(route.split('?')[0], 'materiale/C2-L007/C2');
  assert.equal(params.get('raccolta'), collection);
  assert.deepEqual(JSON.parse(Buffer.from(params.get('caso'), 'base64url')), value);
  assert.ok(!JSON.stringify(clean).includes('PRIVATE'));
});

test('native practice and recovery inherit context; reload and explicit different cases resolve independently', () => {
  const practice = resolveStudyNavigation('prova/run-123/2', context);
  assert.equal(practice.path, 'prova/run-123/2');
  assert.equal(practice.context.collection, collection);
  assert.deepEqual(resolveStudyNavigation('#' + practice.route).context, context);
  const next = 'condivisione/ZYXWVUTSRQPONMLKJIHGFEDC';
  const recovery = resolveStudyNavigation('materiale/C2-L007?caso=' + token + '&raccolta=' + encodeURIComponent(next), context);
  assert.equal(recovery.context.collection, next);
});

test('returning to a previously bare history entry does not attach the most recent collection', () => {
  const prior = { path: 'materiale/C1-L001/C1', context: null };
  const result = resolveStudyNavigation(prior.path, context, prior);
  assert.equal(result.context, null);
  assert.equal(result.route, 'materiale/C1-L001/C1');
  assert.equal(resolveStudyNavigation('prova/new-run', context, prior).context.collection, collection);
});

test('deliberate exits clear context instead of making a global last-collection preference', () => {
  for (const route of ['home', 'risorse', 'studio', 'discipline', 'raccolte', 'strumento/LAB3D-04']) {
    const result = resolveStudyNavigation(route, context);
    assert.equal(result.context, null, route);
    assert.equal(result.route, route);
  }
});

test('invalid, oversized or ambiguous explicit contexts clear the previous case', () => {
  const malformed = ['caso=broken', 'caso=' + 'a'.repeat(6001), 'raccolta=' + collection,
    'caso=' + token + '&caso=' + token,
    'caso=' + token + '&raccolta=javascript%3Aalert(1)',
    'caso=' + token + '&raccolta=https%3A%2F%2Fexample.test',
    'caso=' + token + '&raccolta=' + collection + '&raccolta=' + collection];
  for (const query of malformed) {
    const result = resolveStudyNavigation('materiale/C2-L007/C2?' + query, context);
    assert.equal(result.context, null);
    assert.equal(result.route, 'materiale/C2-L007/C2');
  }
  assert.equal(resolveStudyNavigation('materiale/C2-L007', context,
    { path: 'materiale/C2-L007', context: { ...context, collection: 'https://example.test' } }).context, null);
});

test('native bank return route stays encoded while only the outer query is parsed', () => {
  const source = 'materiale/C2-L007/C2?caso=' + token + '&raccolta=' + encodeURIComponent(collection);
  const route = 'banco/LAB3D-04/' + encodeURIComponent(source);
  const result = resolveStudyNavigation(withStudyContext(route, context));
  assert.equal(decodeURIComponent(result.path.split('/')[2]), source);
  assert.deepEqual(result.context, context);
});
