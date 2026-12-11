"""Extend the pinned diary build with the wave views, pressure graph and reading sample."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "diario-in-vetrina-20261211"
BASE_MANIFEST = "d7fbdf74e88c79b9b866bac350c4113958da92911c69b452f2d591537e7077bd"
ADDED = {"assets/onde-pianta.webp", "assets/onde-sezione.webp"}
CHANGED = {"index.html", "assets/offerta.css", "assets/vetrina.js"}


def hashes(site):
    return {f.relative_to(site).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in sorted(site.rglob("*")) if f.is_file()}


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Unexpected occurrence count for {old[:80]}")
    return text.replace(old, new)


def extend(site):
    home = site / "index.html"
    text = home.read_text()
    marker = '    <details id="esercizi">'
    text = replace_once(text, marker, (ROOT/"parti/strumenti.html").read_text() + marker)
    edits = {
        'href="/materiali/">Guarda l’anteprima dei materiali': 'href="#fonti-notebook">Prova il notebook dei fluidi',
        '<a href="/materiali/">Anteprima dei materiali</a>': '<a href="#letture">Libro e materiali</a>',
        'Quattro tentativi datati, con gli aiuti registrati tenuti distinti.': 'Due giornate sui fluidi. Puoi rivedere il primo errore e il suggerimento usato per correggerlo.',
        'cambiare il raggio di un tubo in laboratorio, consultare un esempio dal notebook,': 'variare la portata di un tubo, confrontare due viste del banco delle onde, leggere un grafico e consultare una fonte del notebook,',
    }
    for old, new in edits.items():
        text = replace_once(text, old, new)
    home.write_text(text)
    script = site / "assets/vetrina.js"
    text = replace_once(script.read_text(), 'const entry = {...fluidi.entry, observed:',
                        'const entry = {...fluidi.entry,\n      exercise: "In un recipiente entrano 30 mL/s ed escono 20 mL/s, con portate costanti. Di quanto cresce il volume in 3 secondi?",\n      solution: "Ogni secondo restano 10 mL nel recipiente. In 3 secondi il volume aumenta di 30 mL.",\n      observed:')
    script.write_text(text + (ROOT/"parti/ascolto.js").read_text())
    with (site/"assets/offerta.css").open("a") as out:
        out.write("\n" + (ROOT/"parti/strumenti.css").read_text())
    for name in sorted(ADDED):
        shutil.copyfile(ROOT/"public"/name, site/name)


def build(destination):
    baseline = (BASE/"manifest.json").read_bytes()
    if hashlib.sha256(baseline).hexdigest() != BASE_MANIFEST:
        raise ValueError("Unexpected diary baseline")
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        site = Path(temp)/"site"
        subprocess.run([sys.executable, BASE/"build.py", site], check=True)
        if hashes(site) != json.loads(baseline)["files"]:
            raise ValueError("Source build did not reproduce the pinned diary assembly")
        extend(site)
        subprocess.run([sys.executable, ROOT/"verify.py", site], check=True)
        site.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    build(parser.parse_args().destination.resolve())
