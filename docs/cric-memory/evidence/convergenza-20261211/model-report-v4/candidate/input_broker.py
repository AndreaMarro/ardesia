"""Exact source segments only; separate from the historical 39-file broker."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path, PurePosixPath
import zipfile

from pilot_profile import ROLE

PDF_SHA256 = "b14b5c8d264206a90342dc997aefc40776f870532ea057e3928e0efc260a28a9"
PDF_NAME = "_sources/public-excerpt.pdf"
TEXT_NAME = "_sources/pdf-layout.txt"
READ_NAMES = ("review/pages-72-73.txt", "review/page-74.txt")
SOURCE_NAMES = (PDF_NAME, TEXT_NAME)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def safe_name(name):
    p = PurePosixPath(name)
    require(isinstance(name, str) and name and not p.is_absolute()
            and ".." not in p.parts and "\\" not in name and str(p) == name,
            "unsafe archive name")


class Broker:
    def __init__(self, archive, manifest):
        self.archive, self.manifest = Path(archive), Path(manifest)
        self.spec = json.loads(self.manifest.read_bytes())
        require(self.spec.get("schema") == "cric.c2-excerpt-review-inputs.v4",
                "unapproved C2 input schema")
        self.base_sha = self.spec.get("sourceCommit", "")
        require(len(self.base_sha) == 40 and all(c in "0123456789abcdef" for c in self.base_sha),
                "source commit is not pinned")
        require(self.spec.get("publicPdfSHA256") == PDF_SHA256
                and self.spec.get("printedPages") == [72, 73, 74], "wrong PDF or pages")
        require(self.spec.get("notebookAccess") == "NOT_PERFORMED"
                and self.spec.get("externalSourceContents") == "NOT_FETCHED",
                "source access claim is outside this report")
        targets_raw = self.manifest.with_name("root-review-targets.json").read_bytes()
        targets = json.loads(targets_raw)
        require(sha(targets_raw) == self.spec.get("rootTargetsSHA256")
                and targets["source"]["sha256"] == PDF_SHA256
                and [r["id"] for r in targets["candidates"]] ==
                    ["CRIC-EX72-REVIEW", "CRIC-EX73-REVIEW", "CRIC-EX74-REVIEW"],
                "coordinator review targets changed")
        inventory = self.spec.get("files", {})
        require(set(inventory) == set(SOURCE_NAMES + READ_NAMES), "unexpected source inventory")
        self.archive_digest = sha(self.archive.read_bytes())
        require(self.archive_digest == self.spec.get("archiveSHA256"), "archive changed")
        with zipfile.ZipFile(self.archive) as z:
            require(len(z.namelist()) == len(set(z.namelist())) and set(z.namelist()) == set(inventory),
                    "archive inventory mismatch")
            require(sum(i.file_size for i in z.infolist()) <= 4000000 and z.testzip() is None,
                    "oversize or corrupt archive")
            data = {}
            for name in inventory:
                safe_name(name)
                data[name] = z.read(name)
                require(sha(data[name]) == inventory[name], "source hash changed: " + name)
        require(sha(data[PDF_NAME]) == PDF_SHA256, "public PDF bytes changed")
        sources = {TEXT_NAME: data[TEXT_NAME].decode("utf-8")}
        declared = self.spec.get("segments", {})
        require(set(declared) == set(READ_NAMES), "read segments are incomplete")
        pdf_ranges = []
        for name in READ_NAMES:
            joined = ""
            for row in declared[name]:
                source, start, end = row.get("source"), row.get("start"), row.get("end")
                require(source in sources and type(start) is int and type(end) is int
                        and 0 <= start < end <= len(sources[source]), "invalid exact source segment")
                joined += sources[source][start:end]
                pdf_ranges.append((start, end))
            require(joined.encode() == data[name] and 1 <= len(joined) <= 5000,
                    "read text is not an exact bounded source concatenation")
        require(sorted(pdf_ranges) == [(0, self.spec["pdfSplitAt"]),
                                      (self.spec["pdfSplitAt"], len(sources[TEXT_NAME]))],
                "complete three-page extracted text is not covered")
        expected_plan = [{"name": name, "offset": 0, "length": len(data[name].decode())}
                         for name in READ_NAMES]
        require(self.spec.get("readPlans") == {ROLE: expected_plan}, "fixed complete reads differ")
        self.reads = {name: data[name].decode() for name in READ_NAMES}

    def tool(self, name, args):
        require(name == "read_text" and isinstance(args, dict)
                and set(args) == {"name", "offset", "length"}, "unsupported read capability")
        require(args in self.spec["readPlans"][ROLE], "read differs from approved plan")
        file = args["name"]
        with zipfile.ZipFile(self.archive) as z:
            raw = z.read(file)
        require(sha(raw) == self.spec["files"][file], "input changed during work")
        return {"name": file, "sha256": sha(raw), "offset": 0,
                "totalCharacters": len(self.reads[file]), "text": self.reads[file],
                "provenance": {"recordedAt": self.spec["recordedAt"],
                    "pdfSHA256": PDF_SHA256, "printedPages": [72, 73, 74],
                    "segments": self.spec["segments"][file],
                    "sourceHashes": {TEXT_NAME: self.spec["files"][TEXT_NAME]},
                    "reviewTargetIds": ["CRIC-EX72-REVIEW", "CRIC-EX73-REVIEW", "CRIC-EX74-REVIEW"],
                    "referencesInPdf": self.spec["referencesInPdf"],
                    "notebookAccess": "NOT_PERFORMED", "externalSourceContents": "NOT_FETCHED"}}
