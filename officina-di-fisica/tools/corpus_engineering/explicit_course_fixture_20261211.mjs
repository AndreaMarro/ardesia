// Fixture for the disposable observation database. No product authority is changed.
async function grantSyntheticCourse(context, origin, appRoot, dataDirectory) {
  const base = origin.replace(/\/$/, '');
  if (!/^http:\/\/127\.0\.0\.1:\d+$/.test(base)) throw Error('Fixture requires the protocol local server');
  const stateReply = await context.request.get(base + '/api/state');
  if (stateReply.status() !== 200) throw Error('Synthetic identity is unavailable');
  const state = await stateReply.json(), uid = state.user?.id;
  if (!uid || state.user?.role !== 'lettore') throw Error('Expected the protocol synthetic reader');
  const receiptPath = process.env.ASTRA_FIXTURE_RECEIPT;
  if (!receiptPath) throw Error('Missing fixture receipt path');
  const before = await context.request.get(base + '/manuale/C1.json');
  if (before.status() !== 403) throw Error('Public trial unexpectedly has complete access before the explicit fixture');
  const grant = String.raw`
import json, os, sys, tempfile
from pathlib import Path
from server import store
folder = Path(os.environ["ASTRA_DATA"]).resolve()
assert folder.is_dir() and folder.name.startswith("cric-"), "Expected the disposable protocol directory"
assert folder.parent in {Path(tempfile.gettempdir()).resolve(), Path("/private/tmp").resolve()}, "Refuse a non-temporary database"
uid = sys.argv[1]
with store.connect() as db:
    user = db.execute("SELECT id, role FROM users WHERE id=?", (uid,)).fetchone()
    assert user is not None and user["role"] == "lettore"
    assert store.config(db).get("mode", "verifica") == "verifica"
    assert db.execute("SELECT count(*) FROM access WHERE user=?", (uid,)).fetchone()[0] == 0
    db.execute("INSERT INTO access VALUES(?, 'C6', 'verifica')", (uid,))
    assert db.execute("SELECT count(*) FROM access WHERE user=? AND course='C6' AND mode='verifica'", (uid,)).fetchone()[0] == 1
print(json.dumps({"course": "C6", "mode": "verifica", "existingRights": 0, "grantedRows": 1}))
`;
  const proof = JSON.parse(execFileSync(process.env.PYTHON || 'python3', ['-c', grant, uid], {
    cwd: appRoot, env: {...process.env, ASTRA_DATA: dataDirectory}, encoding: 'utf8'
  }));
  const after = await context.request.get(base + '/manuale/C1.json');
  if (after.status() !== 200) throw Error('Explicit synthetic grant did not authorize the native reader');
  const receipt = {observedAt: new Date().toISOString(), purpose: 'DISPOSABLE_TEST_IDENTITY_ONLY',
    publicBeforeStatus: before.status(), explicitGrantAfterStatus: after.status(), ...proof};
  await (await import('node:fs/promises')).appendFile(receiptPath, JSON.stringify(receipt) + '\n');
}

