import test from 'node:test';
import assert from 'node:assert/strict';
import { evidenceLabel, todaySuggestion } from '../static/js/studente-model.js';

const now = 260000;
const page = (course, ...items) => ({ course, now, items });
const entry = (at, due, observed = {}, step = 'retry') => ({
  at, next: { step },
  observed: { due, transferAt: null, assistedCorrectAt: null, reviewedAt: null, delayedAt: null, ...observed },
});
const assisted = entry(1, 86401, { assistedCorrectAt: 86401, reviewedAt: 86401 }, 'explanation');
const reviewed = entry(2, 259220, { transferAt: 20, reviewedAt: 259220 }, 'representation');
const delayed = entry(3, 259221, { transferAt: 21, reviewedAt: 259221, delayedAt: 259221 }, 'representation');

test('Oggi gives a due independent retry priority over earlier reviews across courses', () => {
  const retry = entry(4, now, { transferAt: now - 3 * 86400 });
  const pick = todaySuggestion([page('C2', assisted, reviewed), page('C4', retry)]);
  assert.equal(pick.course, 'C4');
  assert.equal(pick.entry, retry);
});

test('A completed review does not displace a prerequisite or an unresolved first step', () => {
  const prerequisite = entry(230000, 316400, {}, 'prerequisite');
  const open = entry(220000, 306400, {}, 'explanation');
  assert.equal(todaySuggestion([page('C3', reviewed, open, prerequisite)]).entry, prerequisite);
  assert.equal(todaySuggestion([page('C3', reviewed, open)]).entry, open);
});

test('Help before the deadline does not close an otherwise due review', () => {
  const pending = entry(173000, 259400, { assistedCorrectAt: 173001 }, 'explanation');
  assert.equal(todaySuggestion([page('C1', reviewed, pending)]).entry, pending);
  assert.equal(evidenceLabel(pending).key, 'assisted');
});

test('A review remains available ahead of a delayed success without upgrading the evidence', () => {
  assert.equal(todaySuggestion([page('C5', delayed, assisted)]).entry, assisted);
  assert.equal(evidenceLabel(assisted).key, 'assisted');
  assert.equal(evidenceLabel(reviewed).key, 'independent');
  assert.equal(evidenceLabel(delayed).key, 'delayed');
});

test('Among pending recalls, the oldest due time wins, without reordering the notebook', () => {
  const due = entry(170000, 256400);
  const later = entry(172000, 258400);
  const diary = page('C6', later, due);
  Object.freeze(diary.items);
  assert.equal(todaySuggestion([diary]).entry, due);
  assert.equal(todaySuggestion([page('C6')]), null);
});

test('A review without transfer is still active before future work and completed reviews', () => {
  const future = entry(225000, 311400, {}, 'prerequisite');
  const nextTry = { ...assisted, next: { step: 'retry' } };
  const pick = todaySuggestion([page('C2', future, nextTry, reviewed)]);
  assert.equal(pick.entry, nextTry);
  assert.equal(evidenceLabel(pick.entry).key, 'assisted');
});

test('A follow-up still requested after a review precedes ordinary practice', () => {
  const retry = entry(2, 259220, { transferAt: 20, reviewedAt: 259220, assistedCorrectAt: 259220 });
  const open = entry(220000, 306400, {}, 'explanation');
  const chosen = todaySuggestion([page('C1', open), page('C2', retry)]);
  assert.equal(chosen.entry, retry);
  assert.equal(evidenceLabel(retry).key, 'independent');
});
