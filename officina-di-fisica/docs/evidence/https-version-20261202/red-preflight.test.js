import assert from 'node:assert/strict';
import {existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync} from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {fileURLToPath, pathToFileURL} from 'node:url';
import test from 'node:test';

const script = fileURLToPath(new URL('./browser-pubblicazione.mjs', import.meta.url));

// The subprocess uses a launch tripwire, never a browser or a remote endpoint.
function preflight(overrides) {
  const directory = mkdtempSync(path.join(os.tmpdir(), 'cric-https-contract-'));
  const marker = path.join(directory, 'browser-launch-attempted');
  const loader = path.join(directory, 'loader.mjs');
  const fakeBrowser = `import {writeFileSync} from 'node:fs';
    const engine = {launch: async () => {
      writeFileSync(process.env.HTTPS_CONTRACT_TRIPWIRE, 'attempted');
      throw new Error('BROWSER_LAUNCH_FORBIDDEN_IN_CONTRACT_TEST');
    }};
    export const chromium = engine, firefox = engine, webkit = engine;`;
  writeFileSync(loader, `export async function resolve(specifier, context, next) {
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
        HTTPS_CONTRACT_TRIPWIRE: marker, ...overrides},
    });
    assert.equal(result.error, undefined, result.error?.message);
    const report = path.join(directory, [os.platform(), 'chromium', 1440, 'banco'].join('-') + '.json');
    return {status: result.status, launched: existsSync(marker), stderr: result.stderr,
      receipt: existsSync(report) ? JSON.parse(readFileSync(report, 'utf8')) : null};
  } finally { rmSync(directory, {recursive: true, force: true}); }
}

for (const [label, overrides] of [
  ['missing expected SHA', {}],
  ['malformed expected SHA', {OFFICINA_COMMIT_ATTESO: 'abcdef1'}],
  ['unknown verification mode', {OFFICINA_HTTPS_MODE: 'automatic'}],
  ['manual dispatch downgraded to smoke', {GITHUB_EVENT_NAME: 'workflow_dispatch', OFFICINA_HTTPS_MODE: 'smoke'}],
]) {
  test(`preflight rejects ${label} before attempting browser launch`, () => {
    const result = preflight(overrides);
    assert.notEqual(result.status, 0);
    assert.equal(result.launched, false, 'Invalid configuration reached the browser launch boundary');
    assert.equal(result.receipt?.status, 'FAIL');
    assert.equal(result.receipt?.stage, 'configuration');
  });
}
