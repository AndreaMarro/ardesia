"""Additive feedback tables on the existing SQLite/libSQL Core connection.

Like resource_cases, this optional module does not advance the global schema
version: an older deployment can reopen the same archive without its feedback UI.
"""
import base64
import hashlib
import json
import secrets
from datetime import datetime, timezone

from . import hosted
from ..domain.errors import require


SCHEMA = (
    """CREATE TABLE IF NOT EXISTS product_review_profiles(
        user TEXT PRIMARY KEY REFERENCES users(id), name TEXT NOT NULL, declared_role TEXT NOT NULL,
        resume_hash TEXT UNIQUE NOT NULL, created INTEGER NOT NULL, updated INTEGER NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS product_review_records(
        user TEXT NOT NULL REFERENCES users(id), key TEXT NOT NULL, revision INTEGER NOT NULL,
        value TEXT NOT NULL, updated INTEGER NOT NULL, PRIMARY KEY(user,key))""",
    """CREATE TABLE IF NOT EXISTS product_review_events(
        seq INTEGER PRIMARY KEY, user TEXT NOT NULL REFERENCES users(id), request_id TEXT NOT NULL,
        key TEXT NOT NULL, digest TEXT NOT NULL, kind TEXT NOT NULL, base_revision INTEGER NOT NULL,
        revision INTEGER NOT NULL, value TEXT NOT NULL, stamp INTEGER NOT NULL, receipt TEXT NOT NULL,
        UNIQUE(user,request_id))""",
    """CREATE TABLE IF NOT EXISTS product_review_blobs(
        user TEXT NOT NULL REFERENCES users(id), id TEXT NOT NULL, sha TEXT NOT NULL, mime TEXT NOT NULL,
        size INTEGER NOT NULL, complete INTEGER NOT NULL DEFAULT 0, created INTEGER NOT NULL,
        updated INTEGER NOT NULL, PRIMARY KEY(user,id))""",
)


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def iso(stamp):
    return datetime.fromtimestamp(stamp / 1000, timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')


def profile(row):
    return {'id': row['user'], 'name': row['name'], 'role': row['declared_role'],
            'createdAt': iso(row['created']), 'updatedAt': iso(row['updated'])} if row else None


def record(row):
    return {'key': row['key'], 'revision': row['revision'], 'value': json.loads(row['value']),
            'updatedAt': iso(row['updated'])} if row else None


def blob_ref(row):
    return {'id': row['id'], 'sha256': row['sha'], 'mime': row['mime'], 'size': row['size']}


def blob_name(user, key):
    return 'product-review/' + user + '/' + key


class SQLiteReviewRepository:
    def __init__(self, db):
        self.db = db

    def installed(self):
        return bool(self.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='product_review_profiles'").fetchone())

    def prepare(self):
        require(self.db.in_transaction, 'Salvare in una transazione di scrittura.')
        if self.installed():
            return
        for sql in SCHEMA:
            self.db.execute(sql)
        self.db.execute(hosted.FILES_SCHEMA)

    def profile(self, user):
        return profile(self.db.execute('SELECT * FROM product_review_profiles WHERE user=?', (user,)).fetchone()) if self.installed() else None

    def create_profile(self, current, name, role, resume_hash, stamp):
        self.prepare()
        if current and current['role'] == 'lettore' and not self.profile(current['id']):
            uid = current['id']
        else:
            uid = secrets.token_hex(12)
            self.db.execute("INSERT INTO users VALUES(?,?,?,'lettore',?)", (uid, uid + '@prova.invalid', '!', stamp // 1000))
        self.db.execute('INSERT INTO product_review_profiles VALUES(?,?,?,?,?,?)',
                        (uid, name, role, resume_hash, stamp, stamp))
        return self.profile(uid)

    def find_code(self, digest):
        if not self.installed():
            return None
        return profile(self.db.execute("SELECT p.* FROM product_review_profiles p JOIN users u ON u.id=p.user "
                                       "WHERE p.resume_hash=? AND u.role='lettore'", (digest,)).fetchone())

    def rotate_code(self, user, digest, stamp):
        self.db.execute('UPDATE product_review_profiles SET resume_hash=?,updated=? WHERE user=?', (digest, stamp, user))

    def records(self, user, cursor, limit):
        rows = list(self.db.execute('SELECT * FROM product_review_records WHERE user=? AND key>? ORDER BY key LIMIT ?',
                                    (user, cursor, limit + 1)))
        return {'records': [record(row) for row in rows[:limit]],
                'nextCursor': rows[limit - 1]['key'] if len(rows) > limit else None}

    def save(self, user, command, stamp):
        key, request_id, base = (command[k] for k in ('key', 'requestId', 'baseRevision'))
        signature = hashlib.sha256(encode({k: command[k] for k in ('key', 'baseRevision', 'value', 'forceVariant')}).encode()).hexdigest()
        previous = self.db.execute('SELECT digest,receipt FROM product_review_events WHERE user=? AND request_id=?', (user, request_id)).fetchone()
        if previous:
            require(previous['digest'] == signature, 'Questo salvataggio è già stato ricevuto con dati diversi.', 409)
            return json.loads(previous['receipt'])
        old = self.db.execute('SELECT * FROM product_review_records WHERE user=? AND key=?', (user, key)).fetchone()
        revision = old['revision'] if old else 0
        if command['forceVariant'] or revision != base:
            # Keep the competing edit as a distinct, durable reviewer-owned record.
            # A stale tab must never silently replace the other device's revision.
            variant_key = 'conflict:' + secrets.token_hex(16)
            value = dict(command['value'], type='conflict', originalType=command['value']['type'],
                         conflictOf=key, conflictingRevision=revision)
            self.db.execute('INSERT INTO product_review_records VALUES(?,?,1,?,?)', (user, variant_key, encode(value), stamp))
            variant = {'key': variant_key, 'revision': 1, 'value': value, 'updatedAt': iso(stamp)}
            result = {'outcome': 'conflict', 'requestId': request_id, 'record': record(old), 'variant': variant}
        else:
            revision += 1
            self.db.execute('INSERT INTO product_review_records VALUES(?,?,?,?,?) ON CONFLICT(user,key) DO UPDATE SET '
                            'revision=excluded.revision,value=excluded.value,updated=excluded.updated',
                            (user, key, revision, command['raw'], stamp))
            result = {'outcome': 'saved', 'requestId': request_id,
                      'record': {'key': key, 'revision': revision, 'value': command['value'], 'updatedAt': iso(stamp)}}
        self.db.execute('INSERT INTO product_review_events(user,request_id,key,digest,kind,base_revision,revision,value,stamp,receipt) '
                        'VALUES(?,?,?,?,?,?,?,?,?,?)',
                        (user, request_id, key, signature, result['outcome'], base, revision, command['raw'], stamp, encode(result)))
        return result

    def owned_blob(self, user, key):
        row = self.db.execute('SELECT * FROM product_review_blobs WHERE user=? AND id=?', (user, key)).fetchone()
        require(row, 'Immagine non disponibile.', 404)
        return row

    def open_blob(self, user, metadata, stamp, part_size, total_limit):
        # Abandoned partial uploads can be retried for a day; completed evidence
        # is retained. Cleanup is restricted to this authenticated reviewer's rows.
        old = list(self.db.execute('SELECT id FROM product_review_blobs WHERE user=? AND complete=0 AND updated<?',
                                   (user, stamp - 86_400_000)))
        for row in old:
            self.db.execute('DELETE FROM hosted_file_parts WHERE name=?', (blob_name(user, row['id']),))
            self.db.execute('DELETE FROM product_review_blobs WHERE user=? AND id=?', (user, row['id']))
        key = metadata['id']
        current = self.db.execute('SELECT * FROM product_review_blobs WHERE user=? AND id=?', (user, key)).fetchone()
        if current:
            require(blob_ref(current) == metadata, 'Immagine già presente con metadati diversi.', 409)
        else:
            total = self.db.execute('SELECT COALESCE(SUM(size),0) FROM product_review_blobs WHERE user=?', (user,)).fetchone()[0]
            require(total + metadata['size'] <= total_limit, 'Archivio immagini pieno (64 MiB per persona). Esporta la copia e segnala il limite.', 413)
            self.db.execute('INSERT INTO product_review_blobs VALUES(?,?,?,?,?,0,?,?)',
                            (user, key, metadata['sha256'], metadata['mime'], metadata['size'], stamp, stamp))
            current = self.owned_blob(user, key)
        parts = [row[0] for row in self.db.execute('SELECT part FROM hosted_file_parts WHERE name=? ORDER BY part', (blob_name(user, key),))]
        return {'ref': blob_ref(current), 'complete': bool(current['complete']), 'parts': parts, 'partSize': part_size}

    def blob_part(self, user, key, index, raw, stamp, part_size):
        row = self.owned_blob(user, key)
        require(not row['complete'] and index * part_size < row['size'], 'Parte dell’immagine inattesa.', 409)
        require(len(raw) == min(part_size, row['size'] - index * part_size), 'Lunghezza della parte errata.')
        name = blob_name(user, key)
        old = self.db.execute('SELECT data FROM hosted_file_parts WHERE name=? AND part=?', (name, index)).fetchone()
        if old:
            require(old[0] == raw, 'Parte già ricevuta con dati diversi.', 409)
        else:
            self.db.execute('INSERT INTO hosted_file_parts VALUES(?,?,?)', (name, index, raw))
        self.db.execute('UPDATE product_review_blobs SET updated=? WHERE user=? AND id=?', (stamp, user, key))
        return {'part': index}

    def complete_blob(self, user, key, stamp):
        row = self.owned_blob(user, key)
        if row['complete']:
            return {'ref': blob_ref(row), 'complete': True}
        raw = b''.join(r[0] for r in self.db.execute('SELECT data FROM hosted_file_parts WHERE name=? ORDER BY part', (blob_name(user, key),)))
        require(len(raw) == row['size'] and hashlib.sha256(raw).hexdigest() == row['sha'], 'Immagine incompleta. Riprova la sincronizzazione.', 409)
        valid = ((row['mime'] == 'image/png' and raw.startswith(b'\x89PNG\r\n\x1a\n'))
                 or (row['mime'] == 'image/jpeg' and raw.startswith(b'\xff\xd8\xff'))
                 or (row['mime'] == 'image/webp' and raw.startswith(b'RIFF') and raw[8:12] == b'WEBP'))
        require(valid, 'Il file non corrisponde al formato immagine dichiarato.')
        self.db.execute('UPDATE product_review_blobs SET complete=1,updated=? WHERE user=? AND id=?', (stamp, user, key))
        return {'ref': blob_ref(row), 'complete': True}

    def read_blob(self, user, key, index, part_size):
        row = self.owned_blob(user, key)
        require(row['complete'] and 0 <= index * part_size < row['size'], 'Immagine non disponibile.', 404)
        part = self.db.execute('SELECT data FROM hosted_file_parts WHERE name=? AND part=?', (blob_name(user, key), index)).fetchone()
        require(part, 'Parte dell’immagine non disponibile.', 404)
        return {'ref': blob_ref(row), 'part': index, 'partSize': part_size, 'data': base64.b64encode(part[0]).decode('ascii')}
