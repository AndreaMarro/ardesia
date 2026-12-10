"""Transactional storage of self-contained SQLite images in PostgreSQL over TLS."""

import hashlib
import os
import sqlite3
import ssl
import tempfile
import threading
from dataclasses import dataclass
from pathlib import Path

from ..domain.errors import Problem


# The SQLite file's own page size is used for storage and comparison.
_HEADER = b"SQLite format 3\x00"
_CACHE = {}
_CACHE_LOCK = threading.Lock()
_UNAVAILABLE = "Archivio temporaneamente non disponibile."


@dataclass(frozen=True)
class Snapshot:
    revision: int
    digest: bytes
    image: bytes


def _settings():
    url = os.environ.get("CRIC_NEON_DATABASE_URL")
    archive = os.environ.get("CRIC_NEON_ARCHIVE")
    if not url or not archive:
        raise Problem(_UNAVAILABLE, 503)
    return url, archive


def _open(url):
    import psycopg
    from psycopg.conninfo import conninfo_to_dict

    try:
        # Never downgrade a caller's certificate-verification policy.
        options = conninfo_to_dict(url)
        root = options.get("sslrootcert") or os.environ.get("PGSSLROOTCERT")
        mode = options.get("sslmode") or os.environ.get("PGSSLMODE")
        if root == "system" and not mode:
            mode = "verify-full"
        mode = mode if mode in {"verify-ca", "verify-full"} else "require"
        overrides = {}
        if root == "system":
            # The bundled libpq may not find the CA store used by this Python runtime.
            cafile = ssl.get_default_verify_paths().cafile
            if cafile and os.path.isfile(cafile):
                overrides["sslrootcert"] = cafile
        return psycopg.connect(url, sslmode=mode, connect_timeout=10, prepare_threshold=None, **overrides)
    except psycopg.Error as error:
        raise Problem(_UNAVAILABLE, 503) from error


def _lock(pg, archive):
    # READ COMMITTED gives the query AFTER this lock the latest committed version.
    # A writer waiting inside REPEATABLE READ could otherwise reuse a stale snapshot.
    pg.execute("SET TRANSACTION ISOLATION LEVEL READ COMMITTED")
    pg.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 1))", (archive,))


def _cache_key(url, archive):
    return hashlib.sha256(url.encode()).digest(), archive


def _remember(key, snapshot):
    with _CACHE_LOCK:
        previous = _CACHE.get(key)
        if previous is None or snapshot.revision >= previous.revision:
            _CACHE[key] = snapshot


def _page_size(image):
    if len(image) < 100 or not image.startswith(_HEADER):
        raise ValueError("Immagine SQLite non valida.")
    size = int.from_bytes(image[16:18], "big")
    size = 65536 if size == 1 else size
    if size < 512 or size > 65536 or size & (size - 1) or len(image) % size:
        raise ValueError("Dimensione delle pagine SQLite non valida.")
    return size


def _full_image(pg, archive, length, digest):
    chunks = []
    for expected, (ordinal, data) in enumerate(pg.execute(
        "SELECT ordinal, data FROM cric_sqlite_pages WHERE archive=%s ORDER BY ordinal",
        (archive,),
    )):
        if ordinal != expected:
            raise ValueError("Sequenza di pagine SQLite incompleta.")
        chunks.append(data)
    image = b"".join(chunks)
    if len(image) != length or hashlib.sha256(image).digest() != digest:
        raise ValueError("Immagine SQLite incoerente con la ricevuta.")
    size = _page_size(image)
    if any(len(chunk) != size for chunk in chunks):
        raise ValueError("Pagina SQLite di lunghezza imprevista.")
    return image


def _refresh_image(pg, archive, previous, length, digest):
    # Revisions belong to pages, including pages reinserted after a truncation.
    # An intermediate revision need never be retrieved by the reader.
    size = _page_size(previous.image)
    image = bytearray(previous.image[:length])
    if len(image) < length:
        image.extend(bytes(length - len(image)))
    for ordinal, data in pg.execute(
        "SELECT ordinal, data FROM cric_sqlite_pages WHERE archive=%s "
        "AND changed_revision > %s ORDER BY ordinal", (archive, previous.revision),
    ):
        if ordinal == 0 and len(data) != size:
            # VACUUM can change the page size. The writer stamps all new pages.
            size = len(data)
            image = bytearray(length)
        start = ordinal * size
        if not size or len(data) != size or start + size > length:
            return None
        image[start:start + size] = data
    if hashlib.sha256(image).digest() != digest:
        return None
    return bytes(image)


def _load(pg, archive, key, *, use_cache=True):
    row = pg.execute(
        "SELECT revision, size_bytes, digest FROM cric_sqlite_archives WHERE archive=%s",
        (archive,),
    ).fetchone()
    if row is None:
        raise Problem(_UNAVAILABLE, 503)
    revision, length, digest = row
    with _CACHE_LOCK:
        previous = _CACHE.get(key)
        if use_cache and previous and (previous.revision, len(previous.image), previous.digest) == row:
            return previous
    image = None
    if use_cache and previous and previous.revision < revision:
        image = _refresh_image(pg, archive, previous, length, digest)
    if image is None:
        image = _full_image(pg, archive, length, digest)
    result = Snapshot(revision, digest, image)
    _remember(key, result)
    return result


def _write_pages(pg, archive, revision, image, old_image=b""):
    size = _page_size(image)
    same_size = bool(old_image) and _page_size(old_image) == size
    changed = (
        (archive, offset // size, image[offset:offset + size], revision)
        for offset in range(0, len(image), size)
        if not same_size or image[offset:offset + size] != old_image[offset:offset + size]
    )
    with pg.cursor() as cursor:
        cursor.executemany(
            "INSERT INTO cric_sqlite_pages (archive, ordinal, data, changed_revision) VALUES (%s, %s, %s, %s) "
            "ON CONFLICT (archive, ordinal) DO UPDATE SET data=EXCLUDED.data, "
            "changed_revision=EXCLUDED.changed_revision",
            changed,
        )
    if old_image and len(old_image) // _page_size(old_image) > len(image) // size:
        pg.execute("DELETE FROM cric_sqlite_pages WHERE archive=%s AND ordinal >= %s",
                   (archive, len(image) // size))


def _check_image(image):
    _page_size(image)
    with tempfile.TemporaryDirectory(prefix="cric-check-") as directory:
        path = Path(directory) / "archive.sqlite3"
        path.write_bytes(image)
        db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        try:
            if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError("Controllo di integrità SQLite fallito.")
        finally:
            db.close()


def import_if_absent(image: bytes) -> bool:
    """Initialize an empty logical archive, preserving the exact supplied bytes."""
    image = bytes(image)
    _check_image(image)
    url, archive = _settings()
    digest = hashlib.sha256(image).digest()
    with _open(url) as pg:
        _lock(pg, archive)
        # Different archives may bootstrap their tables concurrently during provisioning.
        pg.execute("SELECT pg_advisory_xact_lock(hashtext('cric_sqlite_archives'), 0)")
        pg.execute(
            "CREATE TABLE IF NOT EXISTS cric_sqlite_archives (archive text PRIMARY KEY, "
            "revision bigint NOT NULL, size_bytes bigint NOT NULL, digest bytea NOT NULL)"
        )
        pg.execute(
            "CREATE TABLE IF NOT EXISTS cric_sqlite_pages (archive text NOT NULL REFERENCES "
            "cric_sqlite_archives(archive), ordinal integer NOT NULL CHECK (ordinal >= 0), "
            "data bytea NOT NULL, PRIMARY KEY (archive, ordinal))"
        )
        # Upgrade archives provisioned before per-page revisions were available.
        pg.execute("ALTER TABLE cric_sqlite_pages ADD COLUMN IF NOT EXISTS "
                   "changed_revision bigint NOT NULL DEFAULT 1")
        pg.execute("CREATE INDEX IF NOT EXISTS cric_sqlite_pages_revision "
                   "ON cric_sqlite_pages (archive, changed_revision)")
        created = pg.execute(
            "INSERT INTO cric_sqlite_archives VALUES (%s, 1, %s, %s) "
            "ON CONFLICT DO NOTHING RETURNING archive", (archive, len(image), digest),
        ).fetchone()
        if not created:
            return False
        _write_pages(pg, archive, 1, image)
    _remember(_cache_key(url, archive), Snapshot(1, digest, image))
    return True


def export_archive() -> bytes:
    """Export a coherent, SHA-256 verified image, even while writers are active."""
    url, archive = _settings()
    with _open(url) as pg:
        pg.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        return _load(pg, archive, _cache_key(url, archive), use_cache=False).image


class ArchiveConnection:
    """SQLite request connection. Each new transaction reacquires a fresh archive."""

    def __init__(self, readonly):
        self.url, self.archive = _settings()
        self.key = _cache_key(self.url, self.archive)
        self.readonly = readonly
        self.row_factory = sqlite3.Row
        self.closed = False
        self.pg = self.db = self.directory = self.snapshot = None

    def _begin(self):
        if self.closed:
            raise sqlite3.ProgrammingError("Cannot operate on a closed database.")
        if self.db is not None:
            return
        try:
            self.pg = _open(self.url)
            if self.readonly:
                self.pg.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            else:
                _lock(self.pg, self.archive)
            self.snapshot = _load(self.pg, self.archive, self.key)
            if self.readonly:
                # The local image now owns this request's immutable snapshot.
                self.pg.close()
                self.pg = None
            self.directory = tempfile.TemporaryDirectory(prefix="cric-archive-")
            self.path = Path(self.directory.name) / "archive.sqlite3"
            self.path.write_bytes(self.snapshot.image)
            uri = self.path.as_uri() + ("?mode=ro" if self.readonly else "?mode=rw")
            self.db = sqlite3.connect(uri, uri=True)
            self.db.row_factory = self.row_factory
            self.db.execute("PRAGMA foreign_keys=ON")
        except BaseException:
            self._release()
            raise

    def execute(self, sql, parameters=()):
        self._begin()
        return self.db.execute(sql, parameters)

    def executemany(self, sql, parameters):
        self._begin()
        return self.db.executemany(sql, parameters)

    @property
    def in_transaction(self):
        return self.db is not None and self.db.in_transaction

    def _release(self):
        try:
            if self.db is not None:
                self.db.close()
        finally:
            try:
                if self.pg is not None:
                    # An uncommitted transaction, including its writer lock, rolls back.
                    self.pg.close()
            finally:
                if self.directory is not None:
                    self.directory.cleanup()
                self.pg = self.db = self.directory = self.snapshot = None

    def commit(self):
        if self.closed:
            raise sqlite3.ProgrammingError("Cannot operate on a closed database.")
        if self.db is None:
            return
        try:
            self.db.commit()
            if self.readonly:
                return
            if self.snapshot.image[18] == 2 or (self.path.parent / "archive.sqlite3-wal").exists():
                result = self.db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchone()
                if result[0]:
                    raise sqlite3.OperationalError("Checkpoint SQLite occupato.")
            image = self.path.read_bytes()
            if image != self.snapshot.image:
                digest = hashlib.sha256(image).digest()
                _write_pages(self.pg, self.archive, self.snapshot.revision + 1, image, self.snapshot.image)
                revision = self.pg.execute(
                    "UPDATE cric_sqlite_archives SET revision=revision+1, size_bytes=%s, "
                    "digest=%s WHERE archive=%s AND revision=%s RETURNING revision",
                    (len(image), digest, self.archive, self.snapshot.revision),
                ).fetchone()
                if revision is None:
                    raise RuntimeError("Revisione archivio SQLite cambiata durante la scrittura.")
                self.pg.commit()
                _remember(self.key, Snapshot(revision[0], digest, image))
            else:
                self.pg.commit()
        finally:
            self._release()

    def rollback(self):
        if self.closed:
            raise sqlite3.ProgrammingError("Cannot operate on a closed database.")
        self._release()

    def close(self):
        self._release()
        self.closed = True

    def __enter__(self):
        if self.closed:
            raise sqlite3.ProgrammingError("Cannot operate on a closed database.")
        return self

    def __exit__(self, kind, value, traceback):
        try:
            if kind is None:
                self.commit()
        finally:
            self.close()


def connect(*, readonly=False, request_snapshot=False):
    """Match store.connect. Both write modes acquire the lock before loading SQLite."""
    return ArchiveConnection(readonly)
