import assert from 'node:assert/strict';
import {existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync} from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {fileURLToPath, pathToFileURL} from 'node:url';
import test from 'node:test';
import {releaseContract, readRelease, awaitRelease, assertStableRelease} from './https-release-contract.mjs';

const script = fileURLToPath(new URL('./browser-pubblicazione.mjs', import.meta.url));
const expected = 'a'.repeat(40), previous = 'c'.repeat(40), source = 'b'.repeat(40);

// The subprocess uses a launch tripwire, never a browser or a remote endpoint.
function preflight(overrides) {
  const directory = mkdtempSync(path.join(os.tmpdir(), 'cric-https-contract-'));
  const marker = path.join(directory, 'browser-launch-attempted');
  const importMarker = path.join(directory, 'browser-driver-imported');
  const loader = path.join(directory, 'loader.mjs');
  const fakeBrowser = `import {writeFileSync} from 'node:fs';
    const engine = {launch: async () => {
      writeFileSync(process.env.HTTPS_CONTRACT_TRIPWIRE, 'attempted');
      throw new Error('BROWSER_LAUNCH_FORBIDDEN_IN_CONTRACT_TEST');
    }};
    export const chromium = engine, firefox = engine, webkit = engine;`;
  writeFileSync(loader, `import {writeFileSync} from 'node:fs';
  export async function resolve(specifier, context, next) {
    if (specifier === 'playwright') writeFileSync(process.env.HTTPS_CONTRACT_IMPORT_TRIPWIRE, 'attempted');
    const source = specifier === 'playwright' ? ${JSON.stringify(fakeBrowser)}
      : specifier === 'pngjs' ? 'export const PNG = {};' : null;
    return source === null ? next(specifier, context)
      : {url: 'data:text/javascript,' + encodeURIComponent(source), shortCircuit: true};
  }\n`);
  try {
    const result = spawnSync(process.execPath, ['--no-warnings', '--experimental-loader', pathToFileURL(loader).href, script], {
      encoding: 'utf8', timeout: 10000,
      env: {...process.env, OFFICINA_BASE_URL: 'https://example.invalid',
        ASTRA_EVIDENCE: directory, OFFICINA_HTTPS_MODE: 'release', OFFICINA_COMMIT_ATTESO: '',
        OFFICINA_TEST_COMMIT: 'b'.repeat(40), GITHUB_EVENT_NAME: '', GITHUB_SHA: '',
        HTTPS_CONTRACT_TRIPWIRE: marker, HTTPS_CONTRACT_IMPORT_TRIPWIRE: importMarker, ...overrides},
    });
    assert.equal(result.error, undefined, result.error?.message);
    const report = path.join(directory, [os.platform(), 'chromium', 1440, 'public-access'].join('-') + '.json');
    return {status: result.status, imported: existsSync(importMarker), launched: existsSync(marker), stderr: result.stderr,
      receipt: existsSync(report) ? JSON.parse(readFileSync(report, 'utf8')) : null};
  } finally { rmSync(directory, {recursive: true, force: true}); }
}

for (const [label, overrides] of [
  ['missing expected SHA', {}],
  ['malformed expected SHA', {OFFICINA_COMMIT_ATTESO: 'abcdef1'}],
  ['unknown verification mode', {OFFICINA_HTTPS_MODE: 'automatic'}],
  ['manual dispatch downgraded to smoke', {GITHUB_EVENT_NAME: 'workflow_dispatch', OFFICINA_HTTPS_MODE: 'smoke'}],
  ['push downgraded to smoke', {GITHUB_EVENT_NAME: 'push', OFFICINA_HTTPS_MODE: 'smoke'}],
  ['smoke combined with an expected SHA', {OFFICINA_HTTPS_MODE: 'smoke', OFFICINA_COMMIT_ATTESO: expected}],
  ['malformed test source SHA', {OFFICINA_COMMIT_ATTESO: expected, OFFICINA_TEST_COMMIT: 'source'}],
]) {
  test(`preflight rejects ${label} before attempting browser launch`, () => {
    const result = preflight(overrides);
    assert.notEqual(result.status, 0);
    assert.equal(result.launched, false, 'Invalid configuration reached the browser launch boundary');
    assert.equal(result.imported, false, 'Invalid configuration imported browser drivers');
    assert.equal(result.receipt?.status, 'FAIL');
    assert.equal(result.receipt?.stage, 'configuration');
  });
}

test('a valid release contract reaches the tripwire and records expected versus test commit', () => {
  const result = preflight({GITHUB_EVENT_NAME: 'workflow_dispatch', OFFICINA_COMMIT_ATTESO: expected});
  assert.equal(result.launched, true);
  assert.equal(result.receipt.status, 'FAIL'); // The tripwire, not a browser run.
  assert.equal(result.receipt.stage, 'browser');
  assert.equal(result.receipt.verification, 'PINNED_RELEASE');
  assert.equal(result.receipt.expectedCommit, expected);
  assert.equal(result.receipt.testCommit, source);
  assert.deepEqual(result.receipt.observedCommits, {first: null, beforePath: null, afterPath: null});
  for (const hash of Object.values(result.receipt.testSourcesSha256)) assert.match(hash, /^[a-f0-9]{64}$/);
});

test('PR smoke must be explicit and does not attest the candidate commit', () => {
  const result = preflight({GITHUB_EVENT_NAME: 'pull_request', OFFICINA_HTTPS_MODE: 'smoke'});
  assert.equal(result.launched, true);
  assert.equal(result.receipt.verification, 'OBSERVED_RELEASE_SMOKE');
  assert.equal(result.receipt.expectedCommit, null);
  assert.equal(result.receipt.testCommit, source);
});

test('default CLI mode requires an exact SHA and never normalizes its value', () => {
  assert.throws(() => releaseContract({}), /OFFICINA_COMMIT_ATTESO/);
  for (const value of ['abc123', expected.toUpperCase(), expected + ' ', ' ' + expected]) {
    assert.throws(() => releaseContract({OFFICINA_COMMIT_ATTESO: value}), /OFFICINA_COMMIT_ATTESO/);
  }
  assert.deepEqual(releaseContract({OFFICINA_COMMIT_ATTESO: expected}), {
    mode: 'release', expectedCommit: expected, testCommit: null, verification: 'PINNED_RELEASE',
  });
});

test('health accepts only a successful response with a complete commit', async () => {
  const calls = [];
  const request = {get: async (url, options) => {
    calls.push({url, timeout: options.timeout});
    return {status: () => 200, json: async () => ({commit: expected})};
  }};
  assert.equal(await readRelease(request, 'https://example.invalid'), expected);
  assert.equal(calls[0].url, 'https://example.invalid/api/health');
  assert.ok(calls[0].timeout > 0 && calls[0].timeout <= 15000);
});

for (const [label, response, error] of [
  ['HTTP failure', {status: () => 503, json: async () => {throw new Error('must not parse an error response');}}, /status 200/],
  ['invalid JSON', {status: () => 200, json: async () => {throw new SyntaxError('invalid JSON');}}, /invalid JSON/],
  ['missing commit', {status: () => 200, json: async () => ({})}, /commit completo valido/],
  ['malformed commit', {status: () => 200, json: async () => ({commit: previous.slice(0, 7)})}, /commit completo valido/],
]) {
  test(`health rejects ${label}`, async () => {
    await assert.rejects(readRelease({get: async () => response}, 'https://example.invalid'), error);
  });
}

test('a pending release can converge to the explicitly expected commit', async () => {
  const values = [previous, expected], observed = [], waits = [];
  let time = 0;
  const release = await awaitRelease(releaseContract({OFFICINA_COMMIT_ATTESO: expected}), async () => values.shift(), {
    now: () => time, sleep: async ms => {waits.push(ms); time += ms;},
    timeoutMs: 10, intervalMs: 3, observed: value => observed.push(value),
  });
  assert.equal(release, expected);
  assert.deepEqual(observed, [previous, expected]);
  assert.deepEqual(waits, [3]);
});

test('a stale release fails at the bounded deadline with both commits retained', async () => {
  let time = 0;
  const observed = [];
  await assert.rejects(awaitRelease(releaseContract({OFFICINA_COMMIT_ATTESO: expected}), async () => previous, {
    now: () => time, sleep: async ms => {time += ms;}, timeoutMs: 8, intervalMs: 3,
    observed: value => observed.push(value),
  }), error => error.actual === previous && error.expected === expected);
  assert.equal(time, 8);
  assert.equal(observed.length, 4);
});

test('explicit smoke observes once without waiting for the test source commit', async () => {
  let reads = 0;
  const contract = releaseContract({OFFICINA_HTTPS_MODE: 'smoke', OFFICINA_TEST_COMMIT: source});
  assert.equal(await awaitRelease(contract, async () => {reads++; return previous;}, {
    sleep: async () => assert.fail('Smoke must not wait for a deployment'),
  }), previous);
  assert.equal(reads, 1);
  assert.equal(contract.expectedCommit, null);
});

test('a release changing during the path fails the final comparison', () => {
  assert.doesNotThrow(() => assertStableRelease(expected, expected));
  assert.throws(() => assertStableRelease(expected, previous), /cambiato distribuzione/);
});
