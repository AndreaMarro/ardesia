"""Verifica in un tree Git gli ingressi CRIC, i riferimenti locali e la copertura del mandato."""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import posixpath
import re
import subprocess
from urllib.parse import unquote, urlsplit

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--ref", default="HEAD", help="Commit o tree del ramo documentale")
args = parser.parse_args()
here = Path(__file__).resolve().parent


def git(*command):
    return subprocess.check_output(["git", "-C", str(here), *command])


root = Path(git("rev-parse", "--show-toplevel").decode().strip())
dossier = here.relative_to(root).as_posix()
docs = posixpath.dirname(posixpath.dirname(dossier))
files = set(git("ls-tree", "-r", "--full-tree", "--name-only", "-z", args.ref).decode().split("\0"))


@lru_cache(maxsize=None)
def contents(path):
    return git("show", args.ref + ":" + path)


def page(path):
    return contents(path).decode()


def section(text, heading):
    marker = re.search(r"^## " + re.escape(heading) + r"$", text, re.M)
    if not marker:
        raise ValueError(f"Sezione mancante: {heading}")
    return text[marker.end():].split("\n## ", 1)[0]


def check(value, error):
    if not value:
        raise ValueError(error)


receipt = json.loads(contents(dossier + "/consegna-github.json"))
source = receipt["mandate"]
mandate = contents(source["path"])
check(len(mandate) == source["bytes"] and hashlib.sha256(mandate).hexdigest() == source["sha256"],
      "I byte del mandato differiscono dalla ricevuta della consegna")
chapters = re.findall(r"^## (\d+)\. ", mandate.decode(), re.M)
check(chapters == list(map(str, range(1, source["sections"] + 1))), "Numerazione delle sezioni del mandato")

handoff = docs + "/HANDOFF-ASTRA-CLAUDE.md"
start = docs + "/START-HERE-20261202.md"
radar = docs + "/RESEARCH-RADAR-20261202.md"
next_page = "docs/ops/NEXT-SESSION-PROMPT.md"
current = page(handoff).split("\n## Consegne precedenti", 1)[0]
outcomes = re.findall(r"^(\d+)\. ", section(mandate.decode(), "29. Risultati attesi"), re.M)
coverage = section(current, "Dal mandato a ciò che è disponibile")
rows = re.findall(r"^\| ([\d, ]+) · ", coverage, re.M)
mapped = [n for row in rows for n in re.findall(r"\d+", row)]
check(len(outcomes) == source["expectedOutcomesInSection29"] and Counter(mapped) == Counter(outcomes),
      "Il raccordo con i risultati attesi contiene numeri mancanti o duplicati")

entry_pages = {
    handoff: current,
    start: page(start).split("\n## Mandato e ricognizioni", 1)[0],
    next_page: page(next_page).split("\n## Consegne precedenti", 1)[0],
    radar: section(page(radar), "Registro delle opportunità"),
    dossier + "/pubblico/README.md": page(dossier + "/pubblico/README.md"),
}
checked = set()
for path, text in entry_pages.items():
    for href in re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", text):
        url = urlsplit(href)
        if url.scheme or url.netloc:
            continue
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), unquote(url.path))) if url.path else path
        check(target in files, f"Destinazione mancante da {path}: {href}")
        if url.fragment:
            # I titoli usati da questi ingressi sono testo semplice. GitHub conserva lettere accentate e trattini.
            anchors = {re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
                       for title in re.findall(r"^#{1,6} (.+)$", page(target), re.M)}
            check(unquote(url.fragment) in anchors, f"Sezione mancante da {path}: {href}")
        checked.add((path, href))

print(f"Mandato integro, {len(chapters)} sezioni, {len(mapped)}/{len(outcomes)} risultati raccordati, "
      f"{len(checked)} collegamenti locali con destinazione verificata.")
