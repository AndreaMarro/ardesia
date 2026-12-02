import assert from 'node:assert/strict';

const commitPattern = /^[a-f0-9]{40}$/;

// Test configuration only. This does not deploy, authorize publication, or attest assets.
export function releaseContract(env) {
  const mode = env.OFFICINA_HTTPS_MODE || 'release';
  assert.ok(['release', 'smoke'].includes(mode), 'OFFICINA_HTTPS_MODE deve essere release oppure smoke.');
  const expectedCommit = env.OFFICINA_COMMIT_ATTESO || null;
  const testCommit = env.OFFICINA_TEST_COMMIT || null;
  if (['push', 'workflow_dispatch'].includes(env.GITHUB_EVENT_NAME)) {
    assert.equal(mode, 'release', 'Push e dispatch devono verificare una distribuzione esplicita.');
  }
  if (mode === 'release') {
    assert.match(expectedCommit || '', commitPattern, 'OFFICINA_COMMIT_ATTESO richiede una SHA completa di 40 caratteri esadecimali minuscoli.');
  } else {
    assert.equal(expectedCommit, null, 'Lo smoke osserva la release pubblicata: usare release per verificare una SHA attesa.');
  }
  if (testCommit !== null) assert.match(testCommit, commitPattern, 'OFFICINA_TEST_COMMIT deve identificare il commit completo del codice del test.');
  return Object.freeze({mode, expectedCommit, testCommit,
    verification: mode === 'release' ? 'PINNED_RELEASE' : 'OBSERVED_RELEASE_SMOKE'});
}

export async function readRelease(request, base) {
  const response = await request.get(base + '/api/health', {timeout: 15000});
  assert.equal(response.status(), 200, 'La destinazione HTTPS deve rispondere a /api/health con status 200.');
  const {commit} = await response.json();
  assert.match(commit || '', commitPattern, '/api/health deve dichiarare un commit completo valido.');
  return commit;
}

export async function awaitRelease(contract, read, {
  now = () => Date.now(), sleep = ms => new Promise(resolve => setTimeout(resolve, ms)),
  timeoutMs = 4 * 60_000, intervalMs = 3000, observed = () => {},
} = {}) {
  const deadline = now() + timeoutMs;
  let release = await read();
  observed(release);
  if (contract.mode === 'release') {
    while (release !== contract.expectedCommit && now() < deadline) {
      await sleep(Math.min(intervalMs, deadline - now()));
      release = await read();
      observed(release);
    }
    assert.equal(release, contract.expectedCommit, 'La distribuzione attesa deve precedere il collaudo HTTPS.');
  }
  return release;
}

export function assertStableRelease(initial, final) {
  assert.equal(final, initial, 'Il dominio ha cambiato distribuzione durante la misura.');
}
