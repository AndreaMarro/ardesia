"""Independent offline review of the exact observer-source packaging delta.

Mutations are confined to temporary copies. No collector positive path, provider,
browser, live account, repository mutation or evidence relabel is performed.
"""
import ast, base64, hashlib, importlib, json, shutil, sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
w = Path(sys.argv[1] if len(sys.argv) > 1 else "work/corpus-refresh-20261211").resolve()
overlay = w / "hygiene-overlay/officina-di-fisica"
original = w / "hygiene-source-84490"
candidate = w / "candidate/officina-di-fisica"
reference = w / "reference/officina-di-fisica"
sha = lambda value: hashlib.sha256(value).hexdigest()
source_names = ["explicit_course_fixture_20261211.mjs", "observation_protocol_20261211.py"]
rows = []
for name in source_names:
    old = (original / name).read_bytes()
    new = (overlay / "tools/corpus_engineering" / name).read_bytes()
    encoded = (overlay / "docs/evidence/content-quality-20261211/observer-source-packaging-20261211" / (name + ".b64")).read_bytes()
    assert old.endswith(b"\n\n") and new == old[:-1]
    assert base64.b64decode(encoded, validate=False) == old
    if name.endswith(".py"):
        assert ast.dump(ast.parse(old), include_attributes=False) == ast.dump(ast.parse(new), include_attributes=False)
    rows.append({"name": name, "oldSHA256": sha(old), "newSHA256": sha(new),
                 "oldBytes": len(old), "newBytes": len(new),
                 "onlySingleFinalLFRemoved": True, "archiveExact": True})

with TemporaryDirectory(prefix="readonly-packaging-review-") as temporary:
    root = Path(temporary) / "app"
    shutil.copytree(overlay, root)
    for name in ["runtime_fingerprint.py", "pipeline.py"]:
        shutil.copyfile(reference / "tools/corpus_engineering" / name, root / "tools/corpus_engineering" / name)
    shutil.copyfile(original / "observed_epoch_20261211.py", root / "tools/corpus_engineering/observed_epoch_20261211.py")
    sys.path.insert(0, str(root))
    current = importlib.import_module("tools.corpus_engineering.collect_current_20261211")
    layout = importlib.import_module("tools.corpus_engineering.collect_layout_20261211")
    adapter = importlib.import_module("tools.corpus_engineering.observation_protocol_20261211")
    request_dir = "docs/evidence/content-quality-20261211/runtime-observations"
    request = json.loads((candidate / request_dir / "request.json").read_bytes())
    (root / request_dir).mkdir(parents=True, exist_ok=True)
    shutil.copyfile(candidate / request_dir / "request.json", root / request_dir / "request.json")
    manifest_path = root / request["runtimeManifestPath"]
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(candidate / request["runtimeManifestPath"], manifest_path)
    negatives = []
    for name in source_names:
        key = "tools/corpus_engineering/" + name
        source = root / key
        archive = root / "docs/evidence/content-quality-20261211/observer-source-packaging-20261211" / (name + ".b64")
        stored = source.read_bytes()
        encoded = archive.read_bytes()
        raw = (original / name).read_bytes()
        assert current.reviewed_observer_bytes(key) == raw
        for label, changed in [
            ("prefix", b" " + stored),
            ("missing extra LF", stored[:-1]),
            ("restore second LF", stored + b"\n"),
            ("one interior byte", b"X" + stored[1:]),
        ]:
            source.write_bytes(changed)
            try:
                current.reviewed_observer_bytes(key)
            except ValueError:
                negatives.append(name + ": " + label)
            else:
                raise AssertionError("accepted " + label)
        source.write_bytes(stored)
        archive.write_bytes(b"!" + encoded)
        try:
            current.reviewed_observer_bytes(key)
        except ValueError:
            negatives.append(name + ": malformed base64")
        else:
            raise AssertionError("accepted malformed base64")
        mutated = b"X" + raw[1:]
        archive.write_bytes(base64.b64encode(mutated) + b"\n")
        source.write_bytes(mutated[:-1])
        assert current.reviewed_observer_bytes(key) == mutated
        try:
            current.main()
        except ValueError as error:
            expected = ("Disposable fixture helper differs from reviewed bytes"
                        if name.endswith(".mjs") else "Observation adapter differs from reviewed bytes")
            assert str(error) == expected, str(error)
            negatives.append(name + ": coherent pair refused by actual caller pin")
        else:
            raise AssertionError("actual caller accepted coherent mutation")
        source.write_bytes(stored)
        archive.write_bytes(encoded)
    for key in ["../other.py", "tools/corpus_engineering/other.py", "/etc/passwd"]:
        try:
            current.reviewed_observer_bytes(key)
        except ValueError:
            negatives.append("unlisted " + key)
        else:
            raise AssertionError("accepted unlisted path")

    helper = current.reviewed_observer_bytes(request["fixtureHelperPath"]).decode()
    protocols = []
    for specification in request["collectors"]:
        directory = w / "observations-success" / specification["id"]
        raw = (directory / "protocol-original.mjs").read_bytes()
        saved = (directory / "protocol-observed.mjs").read_bytes()
        assert sha(raw) == specification["sourceSha256"]
        reconstructed = adapter.adapt_protocol(
            raw.decode(), specification, request["historicalRuntimeSha256"],
            request["expectedRuntimeSha256"], helper).encode()
        assert reconstructed == saved and sha(reconstructed) == specification["observedProtocolSha256"]
        protocols.append({"id": specification["id"], "sha256": sha(reconstructed), "exactObservedBytes": True})
    layout_request = json.loads((candidate / "docs/evidence/content-quality-20261211/layout-observations/request.json").read_bytes())
    layouts = []
    for group in layout_request["groups"]:
        for specification in group["protocols"]:
            name = Path(specification["sourcePath"]).name
            raw = (w / "layout-success" / group["id"] / "original-protocols" / name).read_bytes()
            assert sha(raw) == specification["sourceSha256"]
            reconstructed = layout.generate(raw.decode(), specification, helper,
                                            layout_request["priorRuntimeSha256"],
                                            layout_request["runtimeSha256"]).encode()
            assert sha(reconstructed) == specification["observedSha256"]
            assert (w / "layout-success" / group["id"] / name).read_bytes() == reconstructed
            layouts.append({"group": group["id"], "name": name, "sha256": sha(reconstructed), "exactObservedBytes": True})
    print(json.dumps({
        "sourcePairs": rows, "negatives": negatives, "negativeCount": len(negatives),
        "ordinaryProtocols": protocols, "layoutProtocols": layouts,
        "calls": {"provider": 0, "browser": 0, "collectorMainPositive": 0},
        "scope": "Actual imported modules without stubs; only temporary copies mutated. Two actual main() caller-pin rejections precede runtime check and subprocess. Pure reconstruction of stored 9+6 protocols."
    }, ensure_ascii=False))
