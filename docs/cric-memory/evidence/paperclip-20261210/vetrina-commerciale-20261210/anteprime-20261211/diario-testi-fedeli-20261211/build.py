"""Reproduce #434 and replace only five approved public text constants."""
import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "diario-materiali-visibili-20261211"
BASE_MANIFEST = "a93c880a1f30252d23245ef6ecce91040386a01a8c97d6e05508256e0903eef6"
CHANGED = {"index.html", "assets/quaderno-esempio.js"}
EDITS = {
    "assets/quaderno-esempio.js": (
        ("delayed:'Riuscito a distanza'", "delayed:'Risposta registrata'"),
        ("independent:'Risulta una risposta corretta su un esercizio di un’altra famiglia, senza aiuti registrati.'",
         "independent:'Risposta corretta registrata in questa giornata, senza aiuti registrati.'"),
        ("delayed:'A distanza di almeno tre giorni risulta una risposta corretta su un’ulteriore famiglia di esercizi, senza aiuti registrati.'",
         "delayed:'Risposta registrata il 9 dicembre.'"),
    ),
    "index.html": (
        ("un altro caso è riuscito a distanza.", "una risposta è registrata."),
        ("Il 6 e il 9 trovi le prove su casi diversi, con gli aiuti registrati sempre visibili.",
         "Il 6 e il 9 trovi le risposte successive, con gli aiuti registrati sempre visibili."),
    ),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def original_manifest():
    raw = (BASE / "manifest.json").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == BASE_MANIFEST, "Unexpected frozen #434 manifest")
    return json.loads(raw)["files"]


def no_symlinks(site):
    # Inspect the real incoming tree before resolve/copytree can erase link evidence.
    site = Path(site)
    require(not site.is_symlink(), "Symlink")
    require(site.is_dir(), "Missing site directory")
    require(not any(p.is_symlink() for p in site.rglob("*")), "Symlink")


def hashes(site):
    return {p.relative_to(site).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(Path(site).rglob("*")) if p.is_file()}


def transform(site, reverse=False):
    for name, changes in EDITS.items():
        path = Path(site) / name
        text = path.read_bytes().decode("utf-8")
        for before, after in (reversed(changes) if reverse else changes):
            old, new = (after, before) if reverse else (before, after)
            require(text.count(old) == 1 and text.count(new) == 0,
                    "Unexpected approved text occurrence: " + name + ": " + old[:75])
            text = text.replace(old, new, 1)
        path.write_bytes(text.encode("utf-8"))


@contextlib.contextmanager
def base_modules():
    # Base verification imports its own build and earlier verifier. Restore both
    # aliases afterwards, so no monkeypatch leaks into subsequent invocations.
    prior = {name: sys.modules.get(name) for name in ("build", "verify")}
    prior_path = list(sys.path)
    try:
        spec = importlib.util.spec_from_file_location("faithful_base434_build", BASE / "build.py")
        build = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(build)
        sys.modules["build"] = build
        sys.modules.pop("verify", None)
        sys.path.insert(0, str(BASE))
        spec = importlib.util.spec_from_file_location("faithful_base434_verify", BASE / "verify.py")
        verifier = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(verifier)
        yield build, verifier
    finally:
        sys.path[:] = prior_path
        for name, value in prior.items():
            if value is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = value


def verify(site, manifest=None):
    incoming = Path(site)
    no_symlinks(incoming)
    site = incoming.resolve()
    baseline = original_manifest()
    actual = hashes(site)
    require(set(actual) == set(baseline), "Unexpected public file")
    with tempfile.TemporaryDirectory() as temp:
        restored = Path(temp) / "restored"
        shutil.copytree(site, restored, symlinks=True)
        transform(restored, reverse=True)
        restored_hashes = hashes(restored)
        with base_modules() as (_, verifier):
            # Rehashed mutations must still encounter the original substantive
            # boundary checks, rather than only an early manifest mismatch.
            verifier.verify(restored, restored_hashes)
        require(restored_hashes == baseline, "Reverse approved text does not recover frozen #434 bytes")
    require({name for name in actual if actual[name] != baseline[name]} == CHANGED,
            "Expected exactly two changed text files")
    expected = manifest if manifest is not None else json.loads((ROOT / "manifest.json").read_text())["files"]
    require(actual == expected, "Manifest SHA mismatch")
    print("PASS same 34 public files; exactly 2 text files changed; five reversible edits; all frozen #434 bytes restored")
    return actual


def assemble(destination):
    original_manifest()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    subprocess.run([sys.executable, "-B", str(BASE / "build.py"), str(destination)], check=True, env=env)
    no_symlinks(destination)
    require(hashes(destination) == original_manifest(), "Frozen #434 build did not reproduce")
    transform(destination)


def build(destination, write_manifest=False):
    destination = Path(destination)
    require(not destination.exists() and not destination.is_symlink(), "Output already exists")
    destination.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        candidate = Path(temp) / "site"
        assemble(candidate)
        actual = verify(candidate, hashes(candidate))
        if write_manifest:
            (ROOT / "manifest.json").write_text(json.dumps({"files": actual}, sort_keys=True, indent=2) + "\n")
        else:
            require(actual == json.loads((ROOT / "manifest.json").read_text())["files"], "Manifest SHA mismatch")
        candidate.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--write-manifest", action="store_true")
    parser.add_argument("site", type=Path)
    args = parser.parse_args()
    if args.verify:
        verify(args.site)
    else:
        build(args.site.absolute(), args.write_manifest)
