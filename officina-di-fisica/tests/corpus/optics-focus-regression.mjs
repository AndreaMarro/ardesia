import { createHash } from 'node:crypto';
import { readFile, writeFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

const [moduleArgument, reportArgument] = process.argv.slice(2);
if (!moduleArgument || !reportArgument) {
  console.error('uso: node outputs/optics-regression.mjs <lente.js> <report.json>');
  process.exit(2);
}

const modulePath = resolve(moduleArgument);
const reportPath = resolve(reportArgument);
const lens = await import(pathToFileURL(modulePath).href + `?run=${Date.now()}`);
const MAX_EXAMPLES = 12;

const abs = (x) => (x < 0n ? -x : x);
const gcd = (a, b) => {
  a = abs(a);
  b = abs(b);
  while (b) [a, b] = [b, a % b];
  return a || 1n;
};
const rat = (n, d = 1n) => {
  if (d === 0n) throw new RangeError('denominatore nullo');
  if (d < 0n) [n, d] = [-n, -d];
  const g = gcd(n, d);
  return { n: n / g, d: d / g };
};
const sub = (a, b) => rat(a.n * b.d - b.n * a.d, a.d * b.d);
const mul = (a, b) => rat(a.n * b.n, a.d * b.d);
const div = (a, b) => rat(a.n * b.d, a.d * b.n);
const neg = (a) => ({ n: -a.n, d: a.d });
const toNumber = (a) => Number(a.n) / Number(a.d);
const compare = (a, b) => (a.n * b.d < b.n * a.d ? -1 : a.n * b.d > b.n * a.d ? 1 : 0);

// Conversione esatta del valore IEEE-754, usata soltanto per i casi dyadici estesi.
function exactDouble(value) {
  if (!Number.isFinite(value)) throw new RangeError('valore non finito');
  if (value === 0) return rat(0n);
  const buffer = new ArrayBuffer(8);
  const view = new DataView(buffer);
  view.setFloat64(0, value, false);
  const bits = view.getBigUint64(0, false);
  const sign = bits >> 63n ? -1n : 1n;
  const exponent = Number((bits >> 52n) & 0x7ffn);
  const fraction = bits & ((1n << 52n) - 1n);
  const significand = exponent === 0 ? fraction : (1n << 52n) | fraction;
  const power = (exponent === 0 ? -1022 : exponent - 1023) - 52;
  return power >= 0
    ? rat(sign * significand * (1n << BigInt(power)))
    : rat(sign * significand, 1n << BigInt(-power));
}

function oracle(p, f, screen) {
  if (compare(p, f) === 0) {
    return { q: null, m: null, type: 'all’infinito', sharp: false, focusState: 'infinite' };
  }
  // Intersezione indipendente di y=-x/p e y=1-x/f:
  // x=f*p/(p-f), y=-f/(p-f).
  const denominator = sub(p, f);
  const q = div(mul(f, p), denominator);
  const m = neg(div(f, denominator));
  let focusState;
  if (q.n < 0n) focusState = 'virtual';
  else if (compare(q, rat(5n)) < 0 || compare(q, rat(65n)) > 0) focusState = 'outside';
  else {
    const delta = sub(q, screen);
    focusState = compare(rat(abs(delta.n), delta.d), rat(1n, 20n)) < 0 ? 'sharp' : 'blur';
  }
  return {
    q,
    m,
    type: q.n > 0n ? 'reale, capovolta' : 'virtuale, diritta',
    sharp: focusState === 'sharp',
    focusState,
  };
}

const screenReadings = {
  infinite: 'nessun fuoco a distanza finita',
  virtual: 'immagine virtuale, non proiettabile',
  outside: 'fuoco oltre la corsa dello schermo',
  sharp: 'a fuoco',
  blur: 'fuori fuoco',
};

const categories = ['q', 'm', 'type', 'sharp', 'focusState', 'readings'];
const failures = Object.fromEntries(categories.map((key) => [key, { count: 0, examples: [] }]));
const expectedStates = { infinite: 0, virtual: 0, outside: 0, sharp: 0, blur: 0 };
const actualStates = { infinite: 0, virtual: 0, outside: 0, sharp: 0, blur: 0, unknown: 0 };
let checks = 0;

function record(category, input, expected, actual, scope) {
  const bucket = failures[category];
  bucket.count++;
  if (bucket.examples.length < MAX_EXAMPLES) bucket.examples.push({ scope, input, expected, actual });
}
const numericEqual = (actual, expected) => {
  if (expected === null) return actual === Infinity;
  return Number.isFinite(actual) && Math.abs(actual - expected) <= 2e-13 * Math.max(1, Math.abs(expected));
};
const readingEqual = (actual, expected) =>
  Array.isArray(actual) && actual.length === expected.length && actual.every((row, i) =>
    Array.isArray(row) && row.length === 3 && row.every((cell, j) =>
      typeof expected[i][j] === 'number' ? numericEqual(cell, expected[i][j]) : Object.is(cell, expected[i][j]),
    ),
  );

function verify(input, fractions, scope, countState = true) {
  const expected = oracle(fractions.p, fractions.f, fractions.screen);
  const actual = lens.solve(input);
  const expectedQ = expected.q === null ? null : toNumber(expected.q);
  const expectedM = expected.m === null ? null : toNumber(expected.m);
  const expectedReadings = [
    ['Distanza immagine q', expected.q === null ? '∞' : expectedQ, 'cm'],
    ['Ingrandimento', expectedM, '×'],
    ['Schermo', screenReadings[expected.focusState], ''],
  ];
  const actualReadings = lens.readings(input, actual);
  if (!numericEqual(actual.q, expectedQ)) record('q', input, expectedQ ?? 'Infinity', actual.q, scope);
  if (expectedM === null ? actual.m !== null : !numericEqual(actual.m, expectedM)) record('m', input, expectedM, actual.m, scope);
  if (actual.type !== expected.type) record('type', input, expected.type, actual.type, scope);
  if (actual.sharp !== expected.sharp) record('sharp', input, expected.sharp, actual.sharp, scope);
  if (actual.focusState !== expected.focusState) record('focusState', input, expected.focusState, actual.focusState, scope);
  if (!readingEqual(actualReadings, expectedReadings)) record('readings', input, expectedReadings, actualReadings, scope);
  if (countState) {
    expectedStates[expected.focusState]++;
    (actualStates[actual.focusState] === undefined ? actualStates.unknown++ : actualStates[actual.focusState]++);
  }
  checks++;
  return {
    input,
    expected: { q: expectedQ ?? 'Infinity', m: expectedM, type: expected.type, sharp: expected.sharp, focusState: expected.focusState, readings: expectedReadings },
    actual: { ...actual, q: Number.isFinite(actual.q) ? actual.q : 'Infinity', readings: actualReadings },
  };
}

const startedAt = new Date().toISOString();
for (let p = 5; p <= 50; p++) {
  for (let f = 5; f <= 25; f++) {
    for (let k = 100; k <= 1300; k++) {
      verify(
        { p, f, screen: k / 20 },
        { p: rat(BigInt(p)), f: rat(BigInt(f)), screen: rat(BigInt(k), 20n) },
        'ui-grid',
      );
    }
  }
  console.log(`griglia: p=${p}/50, stati=${checks}`);
}

const discriminants = [];
const addRationalCase = (p, f, screen, label) => discriminants.push(verify(
  { p, f, screen },
  { p: rat(BigInt(Math.round(p * 100)), 100n), f: rat(BigInt(Math.round(f * 100)), 100n), screen: rat(BigInt(Math.round(screen * 100)), 100n), },
  label,
  false,
));
addRationalCase(30, 12, 20, 'default');
addRationalCase(20, 10, 20, 'real-image');
addRationalCase(5, 10, 10, 'virtual-image');
addRationalCase(12, 12, 20, 'singularity');
addRationalCase(26, 25, 65, 'outside-upper');
for (const screen of [19.55, 19.60, 19.65]) addRationalCase(31, 12, screen, 'near-focus-ticks');
addRationalCase(30, 5, 6.05, 'exact-threshold-q6');
addRationalCase(30, 12, 20.05, 'exact-threshold-q20');
for (const screen of [6.20, 6.30]) addRationalCase(25, 5, screen, 'exact-threshold-q6.25');

const dyadicCases = [
  { p: 39, f: 24.375, screen: 65, label: 'q-at-upper-limit' },
  { p: 39, f: 24.375 - 2 ** -20, screen: 65, label: 'f-below-q65' },
  { p: 39, f: 24.375 + 2 ** -20, screen: 65, label: 'f-above-q65' },
  { p: 12 - 2 ** -20, f: 12, screen: 20, label: 'p-below-singularity' },
  { p: 12 + 2 ** -20, f: 12, screen: 20, label: 'p-above-singularity' },
];
for (const input of dyadicCases) discriminants.push(verify(
  { p: input.p, f: input.f, screen: input.screen },
  { p: exactDouble(input.p), f: exactDouble(input.f), screen: exactDouble(input.screen) },
  input.label,
  false,
));

const fileBytes = await readFile(modulePath);
const totalFailures = Object.values(failures).reduce((sum, item) => sum + item.count, 0);
const report = {
  schemaVersion: 1,
  status: totalFailures === 0 ? 'pass' : 'fail',
  startedAt,
  finishedAt: new Date().toISOString(),
  runtime: { node: process.version, platform: process.platform, arch: process.arch },
  subject: { path: moduleArgument, sha256: createHash('sha256').update(fileBytes).digest('hex') },
  oracle: 'Intersezione razionale BigInt dei raggi y=-x/p e y=1-x/f; soglia stretta esatta |q-screen|<1/20.',
  uiGrid: {
    ranges: { p: '5..50 step 1', f: '5..25 step 1', screen: '5..65 step 1/20' },
    states: 46 * 21 * 1201,
    expectedStates,
    actualStates,
  },
  checks,
  failures,
  totalFailures,
  discriminants,
};
await writeFile(reportPath, JSON.stringify(report, null, 2) + '\n');
console.log(`esito=${report.status} errori=${totalFailures} report=${reportArgument}`);
process.exitCode = totalFailures === 0 ? 0 : 1;
