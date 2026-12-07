"""Prove the cache/rights boundary for the isolated C5 print overlay."""
from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
import tempfile
from unittest.mock import patch
from server import printing, store
from tests.test_hosted_pdf_delivery import HostedPdfDelivery
from tests.test_workflows import Client
from pilot import ADD, CSS

def revision(base, course, book, add=ADD, css=CSS):
    if (course, book) != ("C5", "dispensa"):
        return base
    # Length-framed domain separation covers both HTML link bytes and styling.
    fields = ("CRIC-C5-NATIVE-PILOT-1", base, add, css)
    raw = b"".join(len(b).to_bytes(4, "big")+b for b in (x.encode("utf-8") for x in fields))
    return sha256(raw).hexdigest()[:24]

def main(new_pdf=None):
    t = HostedPdfDelivery()
    with ExitStack() as clean:
        clean.callback(t.doCleanups)
        t.setUp()
        orig = printing.fingerprint
        with store.connect() as db:
            rows = store.published(db)
        old = orig(rows, "C5", "dispensa")
        new = revision(old, "C5", "dispensa")
        assert old != new
        assert new != revision(old, "C5", "dispensa", add=ADD+"\n")
        assert new != revision(old, "C5", "dispensa", css=CSS+"\n")
        assert all(revision(orig(rows,c,k),c,k)==orig(rows,c,k)
                   for c in [f"C{i}" for i in range(1,7)] for k in printing.titles(c)
                   if (c,k)!=("C5","dispensa"))
        old_path=store.ROOT/"materials"/"C5-dispensa.pdf"
        assert old_path.with_suffix(".stamp").read_text().strip()==old
        with patch.object(printing, "fingerprint", side_effect=lambda r,c,k:revision(orig(r,c,k),c,k)):
            t.student.fetch("/download/C5/dispensa", expected=409)  # entitled: prior bundled PDF cannot pass
            Client(t.base).fetch("/download/C5/dispensa", expected=403)
            t.student.fetch("/download/C5/esercizi", expected=200)
            if new_pdf:
                # The only candidate admitted here is the newly rendered native PDF.
                actual=Path(new_pdf).read_bytes()
                assert actual.startswith(b"%PDF-") and actual!=old_path.read_bytes()
                from server.adapters import hosted
                with store.connect() as db:
                    hosted.save_bytes(db, "pdf/"+new, actual)
                assert t.download("C5","dispensa")==sha256(actual).hexdigest()
                Client(t.base).fetch("/download/C5/dispensa", expected=403)
        print(f"PASS scoped stamp: {old} -> {new}; 12 unaffected; prior PDF rejected; rendering tested: {bool(new_pdf)}.")
if __name__=="__main__":
    import sys
    main(sys.argv[1] if len(sys.argv)>1 else None)
