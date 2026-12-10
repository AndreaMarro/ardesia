#!/usr/bin/env python3
"""Verify preserved originals, readable copies and manifests without network access."""
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def git_blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    root = Path(__file__).resolve().parent
    receipt = json.loads((root / "NORMALIZZAZIONE.json").read_text())
    current_manifest = json.loads((root / "MANIFEST.json").read_text())
    current_scope = json.loads((root / "ricerca/PERIMETRO-PUBBLICO.json").read_text())
    archive_path = root / receipt["archive"]["path"]
    archive_bytes = archive_path.read_bytes()
    check(sha256(archive_bytes) == receipt["archive"]["sha256"], "archive SHA-256")
    check(len(archive_bytes) == receipt["archive"]["bytes"], "archive size")
    csv_records = 0
    with zipfile.ZipFile(archive_path) as archive:
        check(archive.testzip() is None, "archive CRC")
        check(len(archive.namelist()) == receipt["archive"]["members"], "archive count")
        old_manifest = json.loads(archive.read("_manifest/MANIFEST.json"))
        old_scope = json.loads(archive.read("_manifest/ricerca/PERIMETRO-PUBBLICO.json"))
        for item in receipt["manifest_originals"]:
            check(sha256(archive.read(item["archive_member"])) == item["sha256"], item["path"])
        expected_scope = json.loads(json.dumps(old_scope))
        for item in receipt["files"]:
            path = item["path"]
            original = archive.read(item["original_storage"]["member"])
            current = (root / path).read_bytes()
            check(sha256(original) == item["original_sha256"] == old_scope["files"][path], path + " original hash")
            check(git_blob(original) == item["original_git_blob_sha"], path + " original blob")
            check(len(original) == item["original_bytes"], path + " original size")
            check(sha256(current) == item["readable_sha256"] == current_scope["files"][path], path + " current hash")
            check(len(current) == item["readable_bytes"], path + " current size")
            if path.endswith(".csv"):
                check(original.count(b"\r") == original.count(b"\r\n"), path + " CRLF only")
                check(current == original.replace(b"\r\n", b"\n"), path + " exact EOL transformation")
                delimiter = ";" if path.startswith("manuale/") else ","
                before = list(csv.reader(io.StringIO(original.decode(), newline=""), delimiter=delimiter))
                after = list(csv.reader(io.StringIO(current.decode(), newline=""), delimiter=delimiter))
                check(before == after, path + " CSV cells")
                check(len(after) == item["csv_rows_including_header"], path + " CSV records")
                csv_records += len(after)
            else:
                check(original.count(b" \n") == 1 and b"  \n" not in original, path + " one non-hard-break space")
                check(current == original.replace(b" \n", b"\n"), path + " exact whitespace transformation")
            expected_scope["files"][path] = item["readable_sha256"]
        expected_scope["normalization"] = current_scope["normalization"]
        check(expected_scope == current_scope, "public-scope fields preserved")
        expected_manifest = dict(old_manifest)
        expected_manifest["readable_copy_normalization"] = current_manifest["readable_copy_normalization"]
        check(expected_manifest == current_manifest, "manifest fields preserved")
    for path, digest in current_scope["files"].items():
        check(sha256((root / path).read_bytes()) == digest, path + " manifest hash")
    for item in current_manifest["exact_artifacts"]:
        data = (root / item["path"]).read_bytes()
        check(sha256(data) == item["sha256"], item["path"] + " exact SHA-256")
        check(git_blob(data) == item["sha"], item["path"] + " exact blob")
        check(len(data) == item["bytes"], item["path"] + " exact size")
    check(csv_records == receipt["verification"]["csv_records_including_headers"], "CSV record total")
    print(json.dumps({"status": "PASS", "normalized_files": len(receipt["files"]),
                      "csv_records_including_headers": csv_records,
                      "current_manifest_files": len(current_scope["files"]),
                      "exact_artifacts_unchanged": len(current_manifest["exact_artifacts"]),
                      "archive_crc": "PASS"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
