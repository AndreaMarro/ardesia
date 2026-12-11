#!/usr/bin/env python3
"""Build a verified successor to the published #428 public package."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / "accesso-diario-20261211"
PREVIOUS_MANIFEST = "07865987a195fd4c449f105abda70697998ddff658d801dc4c2407b2a56ff625"
IMAGE = "media/diario-aperto.webp"
MODIFIED = {"index.html", "prove/c2/index.html", "assets/offerta.css"}


def hashes(site):
    return {
        p.relative_to(site).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(site.rglob("*")) if p.is_file()
    }


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected one occurrence of {old[:90]!r}")
    return text.replace(old, new)


def build(destination):
    baseline_manifest = (PREVIOUS / "manifest.json").read_bytes()
    if hashlib.sha256(baseline_manifest).hexdigest() != PREVIOUS_MANIFEST:
        raise ValueError("The #428 manifest differs from the verified release")
    if destination.exists():
        raise FileExistsError(f"Choose a new directory: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        site = Path(temp) / "site"
        subprocess.run([sys.executable, PREVIOUS / "build.py", site], check=True)
        previous = json.loads(baseline_manifest)["files"]
        if hashes(site) != previous:
            raise ValueError("The 27 public files of #428 were not reproduced")
        index = site / "index.html"
        html = index.read_text()
        for marker, part in (
            ('<section class="wrap hero offer-hero">', "apertura.html"),
            ('<section class="wrap method-section" id="metodo" data-reveal>', "metodo.html"),
            ('<section class="diary-showcase tint" id="diario" data-reveal>', "diario.html"),
        ):
            start = html.index(marker)
            end = html.index("</section>", start) + len("</section>")
            # The pinned sections contain no nested section elements.
            html = replace_once(html, html[start:end], (ROOT / "parti" / part).read_text().strip())
        for old, new in (
            ("Scegli l’argomento che ti serve", "Programma e prezzi"),
            ("Sei microcorsi.<br>Sei prove da aprire.", "I sei microcorsi<br>di Fisica."),
            ("Ogni scheda mostra programma, durata e costo. Apri l’esempio del corso prima di chiedere le prossime date: non serve registrarti.", "Scegli l’argomento che vuoi ripassare. Per ogni corso trovi un esercizio gratuito con la soluzione e un contatto per chiedere ad Andrea le prossime date."),
            ("Una scelta<br>con elementi chiari.", "Da dove<br>cominciare?"),
            ("Le cose utili<br>da sapere.", "Domande frequenti"),
            ("Chiedi le date.<br>Decidi con calma.", "Quando iniziano<br>i corsi?"),
        ):
            html = replace_once(html, old, new)
        index.write_text(html)
        trial = site / "prove/c2/index.html"
        exercise = replace_once(trial.read_text(), '<article class="trial-question">',
                                '<article class="trial-question" id="esercizio" tabindex="-1">')
        exercise = replace_once(exercise, '<p class="label">Un esercizio, tutti i passaggi</p>',
                                '<p class="label">Prova gratuita · C2 Fluidi</p>')
        trial.write_text(exercise)
        with (site / "assets/offerta.css").open("a") as out:
            out.write("\n" + (ROOT / "parti/editoriale.css").read_text())
        shutil.copyfile(ROOT / "public" / IMAGE, site / IMAGE)
        actual = hashes(site)
        if set(actual) != set(previous) | {IMAGE}:
            raise ValueError("Unexpected public file membership")
        if {path for path in previous if actual[path] != previous[path]} != MODIFIED:
            raise ValueError("Unexpected change to the #428 package")
        if actual != json.loads((ROOT / "manifest.json").read_text())["files"]:
            raise ValueError("Candidate bytes differ from the committed manifest")
        subprocess.run([sys.executable, ROOT / "verify.py", site], check=True)
        site.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    build(parser.parse_args().destination.resolve())
