"""Generate/verify an isolated C5 print pilot over the unmodified F5 renderer."""
import argparse
from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import re
from unittest.mock import patch
from urllib.parse import urlsplit
from server import printing, store
from tests.test_hosted_pdf_delivery import HostedPdfDelivery
from tests.test_workflows import Client

BASE = "https://officina-di-fisica.vercel.app/"
LESSON = BASE + "#materiale/C5-L10/C5"
LAB = BASE + "#lab/LAB-C5/C5"
TITLE = "Costruire l’immagine di una lente sottile"
ADD = f'''<aside class="cric-c5-path" aria-label="Continua nel lettore CRIC">
<p><strong>Quaderni CRIC · Ottica</strong></p><p>
<a href="{LESSON}">Rileggi: costruire l’immagine di una lente sottile</a><br>
<a href="{LAB}">Sperimenta: sposta lo schermo nel banco ottico</a></p>
</aside>'''
CSS = '''<style>.cric-c5-path{margin:1em 0;padding:.6em 1em;color:#18243a;
border:1px solid #006b67;border-left:4px solid #006b67;break-inside:avoid}
.cric-c5-path p{margin:.25em 0}.cric-c5-path a{color:#00615e;text-decoration:underline}</style>'''

def overlay(source):
    pattern = r'(<h2\b[^>]*>' + re.escape(TITLE) + r'</h2>)'
    candidate, count = re.subn(pattern, lambda m: m[1]+ADD, source)
    assert count == 1 and candidate.count("<body>") == 1
    candidate = candidate.replace("<body>", CSS+"<body>", 1)
    assert candidate.replace(CSS, "").replace(ADD, "") == source
    for url in (LESSON, LAB):
        assert candidate.count(f'href="{url}"') == 1
        assert urlsplit(url).scheme == "https"
    return candidate

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--print-native", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    t = HostedPdfDelivery()
    with ExitStack() as clean:
        clean.callback(t.doCleanups)
        t.setUp()
        anon = Client(t.base)
        anon.fetch("/download/C5/dispensa", expected=403)
        t.student.fetch("/download/C5/dispensa", expected=200)  # C6 includes C1–C5.
        other = Client(t.base).register("altro-corso@example.test")
        other_id = other.fetch("/api/state")["user"]["id"]
        with store.connect() as db:
            db.execute("INSERT INTO access VALUES(?, 'C4', 'verifica')", (other_id,))
            db.execute("DELETE FROM access WHERE user=? AND course='C6'", (t.uid,))
        other.fetch("/download/C5/dispensa", expected=403)
        t.student.fetch("/download/C5/dispensa", expected=403)
        with store.connect() as db:
            db.execute("INSERT INTO access VALUES(?, 'C5', 'verifica')", (t.uid,))
            rows = store.published(db)
        assert any(r["id"] == "LAB-C5" and r["kind"] == "lab" for r in rows)
        assert any(r["id"] == "C5-L10" and r["title"] == TITLE for r in rows)
        for book in ("dispensa", "esercizi"):
            path = store.ROOT/"materials"/f"C5-{book}.pdf"
            assert t.download("C5", book) == sha256(path.read_bytes()).hexdigest()
        source = printing.document(rows, "C5", "dispensa")
        candidate = overlay(source)
        (args.out/"C5-native.html").write_text(candidate, encoding="utf-8")
        print("PASS C5 shipped PDF bytes (dispensa/esercizi): 403 guest, 403 C4-only, 403 no rights, 200 C6 package, 200 C5; HTML overlay changes only links and their CSS.", flush=True)
        if args.print_native:
            # Pilot only: never place it in materials/ or production storage.
            original = printing.document
            with patch.object(printing, "hosted", SimpleNamespace(enabled=lambda: False)), patch.object(printing, "document", side_effect=lambda *a, **k: overlay(original(*a, **k))):
                printing.generate(rows, "C5", "dispensa", args.out/"unreleased")
if __name__ == "__main__":
    main()
