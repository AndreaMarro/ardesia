// Explicit authorization for synthetic browser fixtures, 11 December 2026.
// This module cannot provision an account on a hosted or persistent database.
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';

export async function grantTestAccess(request, origin, dataDirectory, courses = ['C6']) {
  const base = origin.replace(/\/$/, '');
  assert.match(base, /^http:\/\/127\.0\.0\.1:\d+$/, 'Fixture requires a local test server');
  assert.ok(Array.isArray(courses) && courses.length > 0 && courses.length <= 6);
  assert.equal(new Set(courses).size, courses.length);
  assert.ok(courses.every(course => /^[A-Z][A-Z0-9_-]{0,40}$/.test(course)));
  const chapter = courses.includes('C6') ? 'C1' : courses.find(course => /^C[1-5]$/.test(course));
  assert.ok(chapter, 'Fixture must verify a real authorized physics chapter');
  const response = await request.get(base + '/api/state');
  assert.equal(response.status(), 200);
  const {user} = await response.json();
  assert.equal(user?.role, 'lettore', 'Only the synthetic trial identity is authorized by this fixture');
  const privatePath = '/manuale/' + chapter + '.json';
  assert.equal((await request.get(base + privatePath)).status(), 403, 'Public identity alone grants no complete course');
  const proof = JSON.parse(execFileSync(process.env.PYTHON || 'python3', ['-c', String.raw`
import json, sqlite3, sys, tempfile
from pathlib import Path
folder = Path(sys.argv[1]).resolve(strict=True)
parent = Path(tempfile.gettempdir()).resolve()
parts = folder.relative_to(parent).parts
assert len(parts) in (1, 2) and parts[0].startswith(('officina-', 'cric-')), 'Refuse non-test storage'
assert len(parts) == 1 or parts[1] == 'data', 'Refuse unexpected nested storage'
archive = folder / 'officina.sqlite3'
assert archive.is_file() and not archive.is_symlink() and archive.resolve().parent == folder
uid, courses = sys.argv[2], json.loads(sys.argv[3])
with sqlite3.connect(archive.as_uri() + '?mode=rw', uri=True) as db:
    user = db.execute('SELECT role FROM users WHERE id=?', (uid,)).fetchone()
    assert user is not None and user[0] == 'lettore'
    assert db.execute('SELECT count(*) FROM access WHERE user=?', (uid,)).fetchone()[0] == 0
    db.executemany("INSERT INTO access VALUES(?, ?, 'verifica')", [(uid, course) for course in courses])
    assert db.execute('SELECT count(*) FROM access WHERE user=?', (uid,)).fetchone()[0] == len(courses)
print(json.dumps({'grantedCourses': courses, 'grantedRows': len(courses)}))
`, dataDirectory, user.id, JSON.stringify(courses)], {encoding:'utf8'}));
  assert.equal((await request.get(base + privatePath)).status(), 200, 'Explicit fixture access reaches the native course gate');
  console.log(JSON.stringify({fixture:'temporary explicit course access', observedAt:new Date().toISOString(),
    before:403, after:200, ...proof}));
}
