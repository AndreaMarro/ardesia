"""Local deterministic PDF extraction only. Creates no live binding or native task."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

import fitz

from input_broker import Broker, PDF_SHA256, PDF_NAME, TEXT_NAME, READ_NAMES, sha
from pilot_profile import ROLE


def build(pdf, release_receipt, output):
    pdf, release_receipt, output = Path(pdf).resolve(), Path(release_receipt), Path(output)
    assert sha(pdf.read_bytes()) == PDF_SHA256, "wrong public excerpt"
    release = json.loads(release_receipt.read_bytes())
    assert release["excerptSHA256"] == PDF_SHA256
    assert (output / "root-review-targets.json").is_file(), "root targets must be supplied unchanged"
    assert not (output / "inputs.zip").exists() and not (output / "input-manifest.json").exists()
    pages = []
    with tempfile.TemporaryDirectory(prefix="c2-pdf-extract-") as temp:
        for n in range(1, 4):
            target = Path(temp) / str(n)
            subprocess.run(["pdftotext", "-f", str(n), "-l", str(n), "-layout", "-nopgbrk",
                            str(pdf), str(target)], check=True, timeout=30)
            pages.append(target.read_text())
    first, second = pages[0] + pages[1], pages[2]
    assert 0 < len(first) <= 5000 and 0 < len(second) <= 5000
    references = []
    with fitz.open(pdf) as document:
        assert len(document) == 3
        for n, page in enumerate(document):
            urls = [link["uri"] for link in page.get_links() if link.get("uri")]
            assert len(urls) == 1
            references.append({"printedPage": n + 72, "url": urls[0], "contents": "NOT_FETCHED"})
    files = {PDF_NAME: pdf.read_bytes(), TEXT_NAME: (first + second).encode(),
             READ_NAMES[0]: first.encode(), READ_NAMES[1]: second.encode()}
    archive = output / "inputs.zip"
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_STORED) as z:
        for name, raw in sorted(files.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o600 << 16
            z.writestr(info, raw)
    at = dt.datetime.now(dt.timezone.utc).isoformat()
    manifest = {"schema": "cric.c2-excerpt-review-inputs.v4", "recordedAt": at,
        "sourceCommit": release["sourceCommit"], "publicPdfSHA256": PDF_SHA256,
        "publicPdfURL": "https://cric.studio/estratto-fluidi.pdf", "printedPages": [72, 73, 74],
        "publicationEvidenceSHA256": sha(release_receipt.read_bytes()),
        "publicationEvidence": "source-release-receipt.json",
        "rootTargetsSHA256": sha((output / "root-review-targets.json").read_bytes()),
        "archiveSHA256": sha(archive.read_bytes()), "files": {name: sha(raw) for name, raw in files.items()},
        "pdfSplitAt": len(first), "segments": {
            READ_NAMES[0]: [{"source": TEXT_NAME, "start": 0, "end": len(first), "printedPages": [72, 73]}],
            READ_NAMES[1]: [{"source": TEXT_NAME, "start": len(first), "end": len(first + second), "printedPages": [74]}]},
        "readPlans": {ROLE: [{"name": name, "offset": 0, "length": len(files[name].decode())} for name in READ_NAMES]},
        "referencesInPdf": references, "notebookAccess": "NOT_PERFORMED",
        "externalSourceContents": "NOT_FETCHED",
        "extraction": {"tool": "pdftotext", "flags": ["-layout", "-nopgbrk", "-f N", "-l N"],
                       "version": subprocess.run(["pdftotext", "-v"], capture_output=True, text=True, check=True).stderr.splitlines()[0],
                       "limit": "Text extraction preserves extracted characters, not visual layout or mathematical typesetting."}}
    (output / "input-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    (output / "source-release-receipt.json").write_bytes(release_receipt.read_bytes())
    Broker(archive, output / "input-manifest.json")
    receipt = {"recordedAt": at, "status": "INPUTS_PREPARED_NO_MODEL_NO_BINDING",
               "pdfSHA256": PDF_SHA256, "readCharacters": [len(first), len(second)],
               "manifestSHA256": sha((output / "input-manifest.json").read_bytes()),
               "archiveSHA256": sha(archive.read_bytes()), "providerRequests": 0,
               "nativeRequests": 0, "externalSourceContents": "NOT_FETCHED"}
    (output / "inputs-build-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf"); parser.add_argument("release_receipt"); parser.add_argument("output")
    args = parser.parse_args()
    print(json.dumps(build(args.pdf, args.release_receipt, args.output)))
