#!/usr/bin/env python3
"""Build the landing from the exact published #429 package in an empty directory."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / "apertura-editoriale-20261211"
PREVIOUS_SHA = "f52e71c95af8de6191750f48b3e72dec2c47387037b8e34b6c3142f202aefaf4"
ADDED = {"assets/quaderno-esempio.js", "assets/quaderno-esempio.css", "assets/vetrina.js"}
CHANGED = {"index.html", "diario/index.html", "assets/offerta.css"}
PARTS = ROOT / "parti"


def hashes(site):
    return {p.relative_to(site).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(site.rglob("*")) if p.is_file()}


def replace_once(html, old, new):
    if html.count(old) != 1:
        raise ValueError(f"Unexpected number of occurrences: {old[:80]}")
    return html.replace(old, new)


def section(html, marker):
    start = html.index(marker)
    return html[start:html.index("</section>", start) + len("</section>")]


def exercise(site, number):
    # Reuse the already public trial; never read exercises from the course bank.
    source = (site / f"prove/c{number}/index.html").read_text()
    question = re.search(r'<article class="trial-question"[^>]*>.*?</article>', source, re.S)[0]
    heading = re.search(r"<h2>(.*?)</h2>", question, re.S)[1]
    prompt = re.search(r'<p class="question">.*?</p>', question, re.S)[0]
    solution = re.search(r'<details class="sample-answer">.*?</details>', question, re.S)[0]
    return (f'<details class="prova-corso" id="prova-c{number}"><summary>Prova l’esercizio di C{number}</summary>'
            f'<h4>{heading}</h4>{prompt}{solution}</details>')


def update(site):
    home = site / "index.html"
    html = home.read_text()
    old_diary = section(html, '<section class="diary-showcase tint" id="diario"')
    html = replace_once(html, old_diary, "")
    program = '<section class="wrap course-section" id="programma">'
    html = replace_once(html, program, (PARTS / "diario.html").read_text() + (PARTS / "strumenti.html").read_text() + program)
    old_navigation = re.search(r'<nav aria-label="Navigazione principale">.*?</nav>', html)[0]
    links = '<a href="#diario">Diario</a><a href="#strumenti">Strumenti</a><a href="#programma">Microcorsi</a><a href="#libro">Il libro</a>'
    html = replace_once(html, old_navigation, '<nav aria-label="Navigazione principale">' + links + '</nav>')
    for old, new in (
        ('<p class="editorial-lead">Di quanto cambia la pressione se una sonda scende di venti centimetri nell’acqua? Parti da questo esercizio, oppure scegli l’argomento che vuoi ripassare.</p>',
         '<p class="editorial-lead">Sfoglia il diario di un esercizio, cambia un dato in laboratorio e confronta la tua risposta con lo svolgimento. Puoi provare tutto qui.</p>'),
        ('<a class="btn" href="/prove/c2/#esercizio">Prova gratis l’esercizio sui fluidi', '<a class="btn" href="#diario">Sfoglia il diario'),
        ('<a class="line" href="#programma">Confronta i sei corsi</a>', '<a class="line" href="#strumenti">Prova gli strumenti ↓</a>'),
        ('con <strong>Andrea Marro</strong>', 'con <a href="#recensioni"><strong>Andrea Marro</strong></a>'),
        ('<div class="course-grid">', '<div class="cerca-corso" hidden><label for="tema-corso">Cerca un argomento</label><input id="tema-corso" type="search" placeholder="Es. fluidi, onde, elettricità" maxlength="64"><output for="tema-corso" aria-live="polite"></output></div><div class="course-grid">'),
        ('<a class="line" href="/prove/c2/#esercizio">Apri la spiegazione completa', '<a class="line" href="#prova-c2">Apri la spiegazione completa'),
        ('<a class="line" href="/prove/c2/">Apri la prova sui fluidi', '<a class="line" href="#prova-c2">Apri la prova sui fluidi'),
        ('Puoi aprire un esercizio spiegato per ciascun corso, sfogliare tre pagine originali del libro, leggere le fonti collegate all’estratto e seguire il diario dimostrativo. Non serve un account.',
         'Qui puoi risolvere un esercizio per ciascun corso, cambiare il raggio di un tubo in laboratorio, consultare un esempio dal notebook, sfogliare tre pagine del libro e muoverti fra due giornate del diario.'),
        ('No. Le date e i tentativi mostrati qui sono dimostrativi. Servono a spiegare come distinguere un errore, un aiuto, una risposta senza suggerimenti registrati e una ripresa a distanza.',
         'Le due giornate hanno dati inventati. Puoi seguire il primo tentativo e l’aiuto registrato. Le tue scelte nella vetrina non diventano tentativi personali.'),
        ('<link rel="stylesheet" href="/assets/offerta.css">', '<link rel="stylesheet" href="/assets/quaderno-esempio.css"><link rel="stylesheet" href="/assets/offerta.css">'),
        ('</body>', '<script type="module" src="/assets/vetrina.js"></script></body>'),
    ):
        html = replace_once(html, old, new)
    for n in range(1, 7):
        old = f'<a class="btn" href="/prove/c{n}/">Apri la prova di C{n} <span aria-hidden="true">→</span></a>'
        html = replace_once(html, old, exercise(site, n))
    home.write_text(html)
    sidebar = site / "diario/index.html"
    text = sidebar.read_text()
    text = replace_once(text, 'https://quaderni-ardesia-cric.vercel.app/studente.html#quaderno/esempio', '/#diario')
    text = replace_once(text, 'Sfoglia il diario a due pagine', 'Sfoglia le due pagine nella vetrina')
    sidebar.write_text(text)
    with (site / "assets/offerta.css").open("a") as out:
        out.write("\n" + (PARTS / "vetrina.css").read_text())
    for name in sorted(ADDED):
        shutil.copyfile(ROOT / "public" / name, site / name)


def build(destination):
    baseline = (PREVIOUS / "manifest.json").read_bytes()
    if hashlib.sha256(baseline).hexdigest() != PREVIOUS_SHA:
        raise ValueError("Unexpected #429 manifest")
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        site = Path(temp) / "site"
        subprocess.run([sys.executable, PREVIOUS / "build.py", site], check=True)
        if hashes(site) != json.loads(baseline)["files"]:
            raise ValueError("The published base was not reproduced")
        update(site)
        subprocess.run([sys.executable, ROOT / "verify.py", site], check=True)
        site.rename(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    build(parser.parse_args().destination.resolve())
