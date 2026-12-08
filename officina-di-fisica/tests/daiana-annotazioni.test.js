import test from 'node:test';
import assert from 'node:assert/strict';
import {sanitizeUri, renderAnnotationSVG, archiveCounts} from '../preview/daiana/annotazioni.js';

const fresh = () => import('../preview/daiana/annotazioni.js?test=' + Math.random());
const record = (overrides = {}) => ({
  id: 'observation-1', kind: 'annotation', task: {id: 'task-1', number: '1', title: 'Ritrovare il ragionamento'},
  candidate: {version: 'review-test', codeCommit: '76072e798031e168569f8437b6faaf5e963382e5'},
  createdAt: '2026-12-07T14:00:00.000Z', updatedAt: '2026-12-07T14:00:00.000Z',
  page: {uri: 'https://candidate.example/revisione/?vista=affiancata', title: 'Un ragionamento', viewport: {width: 390, height: 800}, document: {width: 390, height: 1800}, scroll: {x: 0, y: 450}, selectedText: 'Prima la previsione', capturedAt: '2026-12-07T14:00:00.000Z', devicePixelRatio: 2},
  observation: {observed: 'Il rimando non è chiaro.', expected: 'Ritrovare la figura.', impact: 'Mi sono fermata.', idea: ''},
  shapes: [{type: 'rectangle', x: 10, y: 550, w: 200, h: 60, width: 3, color: '#b63724'}],
  imageShapes: [], image: null, ...overrides
});
const archive = (entries) => ({schema: 'cric.daiana.annotations', schemaVersion: 1, entries});

test('location metadata preserves native route/variant but excludes credentials and unrelated query data', () => {
  const uri = sanitizeUri('https://person:secret@candidate.example/revisione/?vista=affiancata&cric_review=T12&_vercel_share=private&token=secret&email=someone%40example.org#materiale/C5-L10/C5');
  assert.equal(uri, 'https://candidate.example/revisione/?vista=affiancata#materiale/C5-L10/C5');
  assert.equal(sanitizeUri('https://candidate.example/#access_token=secret'), 'https://candidate.example/');
  assert.equal(sanitizeUri('javascript:alert(1)'), '');
  assert.equal(sanitizeUri('https://candidate.example/#%E0%A4%A'), '');
});

test('hub annotations keep an absent page URI empty through archive round trips', async () => {
  for (const uri of ['', '   ', undefined, null]) {
    assert.equal(sanitizeUri(uri), '', 'Missing page metadata must not become the fallback origin');
    assert.equal(sanitizeUri(uri, 'https://candidate.example/'), '');
  }
  const api = await fresh();
  const item = record();
  item.page = {...item.page, uri: '', title: '', viewport: {width: 0, height: 0}, document: {width: 0, height: 0}, scroll: {x: 0, y: 0}, selectedText: '', devicePixelRatio: 1};
  item.shapes = [];
  await api.importArchive(archive([item]));
  const exported = await api.exportArchive();
  assert.equal(exported.entries[0].page.uri, '');
  assert.deepEqual(exported.entries[0].page.viewport, {width: 0, height: 0});
  assert.equal((await api.importArchive(exported)).unchanged, 1);
  assert.equal((await api.exportArchive()).entries.length, 1);
});

test('page-only evidence labels its missing background and escapes user content', () => {
  const item = record();
  item.page.title = '<script>alert("x")</script>';
  item.shapes.push({type: 'point', x: 30, y: 40, width: 3, color: '#b63724', label: '</text><script>x</script>'});
  const svg = renderAnnotationSVG(item);
  assert.match(svg, /non è uno screenshot/);
  assert.match(svg, /&lt;script&gt;/);
  assert.doesNotMatch(svg, /<script/);
  assert.match(svg, /y="550"/);
  assert.throws(() => renderAnnotationSVG(item, 'https://external.example/pixel.png'), /non valido/);
  assert.throws(() => renderAnnotationSVG({...item, shapes: [{type: 'point', x: '" onload="bad', y: 0, width: 3}]}), /Coordinate/);
});

test('complete archive fallback is exportable; same-ID import merges without erasing or duplicating identical entries', async () => {
  const api = await fresh();
  const original = record();
  const first = await api.importArchive(archive([original]));
  assert.equal(first.imported, 1);
  assert.equal(first.persisted, false);
  assert.match(first.storageError, /questa scheda/);
  const exported = await api.exportArchive();
  assert.equal(exported.entries.length, 1);
  assert.deepEqual(exported.entries[0].candidate, original.candidate);
  assert.equal(exported.entries[0].page.scroll.y, 450);
  const second = await api.importArchive(exported);
  assert.equal(second.unchanged, 1);
  assert.equal((await api.exportArchive()).entries.length, 1);
  const changed = record({observation: {...original.observation, observed: 'Una seconda osservazione indipendente.'}});
  const third = await api.importArchive(archive([changed]));
  assert.equal(third.conflicts, 1);
  const entries = (await api.exportArchive()).entries;
  assert.equal(entries.length, 2);
  assert.equal(entries.find((entry) => entry.id === original.id).observation.observed, original.observation.observed);
  assert.equal(entries.find((entry) => entry.conflictOf === original.id).observation.observed, changed.observation.observed);
  assert.equal((await api.importArchive(archive([changed]))).unchanged, 1);
  assert.equal((await api.exportArchive()).entries.length, 2);
});

test('a point without an optional label round-trips without creating a false conflict', async () => {
  const api = await fresh();
  const item = record({shapes: [{type: 'point', x: 10, y: 30, width: 3, color: '#b63724'}]});
  await api.importArchive(archive([item]));
  assert.equal((await api.importArchive(archive([item]))).unchanged, 1);
});

test('invalid later entry prevents all writes, including oversized, nonfinite, external, and forged-image inputs', async () => {
  const cases = [
    record({id: 'invalid', shapes: [{type: 'point', x: -1, y: 5, width: 3}]}),
    record({id: 'invalid', shapes: [{type: 'point', x: Infinity, y: 5, width: 3}]}),
    record({id: 'invalid', image: {width: 100, height: 100, dataUrl: 'https://external.example/image.png'}}),
    record({id: 'invalid', image: {width: 100, height: 100, dataUrl: 'data:image/svg+xml;base64,PHN2Zy8+'}}),
    record({id: 'invalid', image: {width: 100, height: 100, dataUrl: 'data:image/png;base64,SGVsbG8='}})
  ];
  for (const invalid of cases) {
    const api = await fresh();
    await assert.rejects(api.importArchive(archive([record(), invalid])));
    assert.equal((await api.exportArchive()).entries.length, 0);
  }
});

test('real image bytes and image-plane marks survive backup; page marks remain separate', async () => {
  const api = await fresh();
  const dataUrl = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Wl6l0sAAAAASUVORK5CYII=';
  const item = record({
    image: {name: 'screenshot.png', mime: 'image/png', width: 1, height: 1, size: 68, hash: '', dataUrl},
    imageShapes: [{type: 'point', x: 0, y: 0, width: 2, color: '#112233', label: 'A'}]
  });
  await api.importArchive(archive([item]));
  const output = await api.exportArchive();
  assert.equal(output.entries[0].image.dataUrl, dataUrl);
  assert.equal(output.entries[0].image.contentIncluded, true);
  const svg = renderAnnotationSVG(output.entries[0], output.entries[0].image.dataUrl);
  assert.match(svg, /<image /);
  assert.match(svg, /#112233/);
  assert.doesNotMatch(svg, /y="550"/);
  assert.deepEqual(archiveCounts(output.entries), {annotations: 1, drafts: 0, images: 1, pageMarks: 1, imageMarks: 1});
  await assert.rejects(api.importArchive(archive([record({id: 'bad-size', image: {...item.image, width: 2}})])), /dimensioni/);
});

test('reviewer scopes isolate identical IDs and never adopt legacy or another person implicitly', async () => {
  const api = await fresh();
  const scoped = (scope, observed) => ({...archive([record({storageScope: scope, observation: {observed}})]), storageScope: scope});
  await api.importArchive(archive([record()]));
  await api.importArchive(scoped('person-a', 'Nota A'), {storageScope: 'person-a'});
  await api.importArchive(scoped('person-b', 'Nota B'), {storageScope: 'person-b'});
  assert.equal((await api.exportArchive({storageScope: 'person-a'})).entries[0].observation.observed, 'Nota A');
  assert.equal((await api.exportArchive({storageScope: 'person-b'})).entries[0].observation.observed, 'Nota B');
  const legacy = await api.exportArchive();
  assert.equal(legacy.storageScope, undefined);
  assert.equal(legacy.entries[0].observation.observed, 'Il rimando non è chiaro.');
  await assert.rejects(api.importArchive(legacy, {storageScope: 'person-a'}), /altro profilo|precedente/);
  await assert.rejects(api.importArchive(scoped('person-a', 'Nota A'), {storageScope: 'person-b'}), /altro profilo/);
  await assert.rejects(api.importArchive(scoped('person-a', 'Nota A')), /altro profilo/);
  const mixed = scoped('person-a', 'Nota A'); mixed.entries.push(record({id: 'foreign', storageScope: 'person-b'}));
  await assert.rejects(api.importArchive(mixed, {storageScope: 'person-a'}), /altro profilo/);
  assert.equal((await api.exportArchive({storageScope: 'person-a'})).entries.length, 1);
  assert.equal((await api.importArchive(await api.exportArchive({storageScope: 'person-a'}), {storageScope: 'person-a'})).unchanged, 1);
});

test('synchronized draft retirement is scoped and checks the exact unchanged recovery version', async () => {
  const api = await fresh(), timestamp = '2026-12-07T14:00:00.000Z';
  for (const storageScope of ['person-a', 'person-b']) {
    await api.importArchive({...archive([record({id: 'draft-same-id', kind: 'draft', storageScope})]), storageScope}, {storageScope});
  }
  assert.equal(await api.retireDraftEntry('draft-same-id', {storageScope: 'person-a', expectedUpdatedAt: '2026-12-06T14:00:00.000Z'}), false);
  assert.equal(await api.retireDraftEntry('draft-same-id', {storageScope: 'person-a'}), false);
  assert.equal(await api.retireDraftEntry('draft-same-id', {storageScope: 'person-a', expectedUpdatedAt: timestamp}), true);
  assert.equal((await api.exportArchive({storageScope: 'person-a'})).entries.length, 0);
  assert.equal((await api.exportArchive({storageScope: 'person-b'})).entries.length, 1);
  await api.importArchive({...archive([record({storageScope: 'person-a'})]), storageScope: 'person-a'}, {storageScope: 'person-a'});
  assert.equal(await api.retireDraftEntry('observation-1', {storageScope: 'person-a', expectedUpdatedAt: timestamp}), false);
  assert.equal((await api.exportArchive({storageScope: 'person-a'})).entries.length, 1);
});

test('full annotation preflight checks image bytes and ownership without writing an archive', async () => {
  const api = await fresh();
  const valid = {...archive([record({storageScope: 'person-a'})]), storageScope: 'person-a'};
  const checked = await api.validateArchive(valid, {storageScope: 'person-a'});
  assert.equal(checked.valid, true); assert.equal(checked.count, 1);
  assert.equal((await api.exportArchive({storageScope: 'person-a'})).entries.length, 0);
  await assert.rejects(api.validateArchive(valid, {storageScope: 'person-b'}), /altro profilo/);
  const badImage = {...valid, entries: [record({storageScope: 'person-a', image: {width: 10, height: 10, dataUrl: 'data:image/png;base64,SGVsbG8='}})]};
  await assert.rejects(api.validateArchive(badImage, {storageScope: 'person-a'}), /byte/);
  assert.equal((await api.exportArchive({storageScope: 'person-a'})).entries.length, 0);
});
