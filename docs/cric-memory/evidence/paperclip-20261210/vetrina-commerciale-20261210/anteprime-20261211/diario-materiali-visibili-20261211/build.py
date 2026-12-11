"""Rebuild #432, restore the complete public diary and expose existing demonstrations."""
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
BASE = ROOT.parent / "scelta-ripasso-20261211"
BASE_MANIFEST = 'cb1b99d56be2abe50e8c0b8f4608ff2465cd1107cc87e7e4cc368bf37838077b'
ADDED = {"assets/baskervville0.woff2"}
CHANGED = {"index.html", "assets/offerta.css", "assets/vetrina.js", "assets/quaderno-esempio.js"}
TOOLS = ("onde-3d", "prova-esame", "laboratorio", "esercizi", "formule-grafici", "lettura-guidata", "fonti-notebook", "letture", "diretta")


def hashes(site):
    return {f.relative_to(site).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
            for f in sorted(site.rglob("*")) if f.is_file()}


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Unexpected occurrence count for {old[:80]}")
    return text.replace(old, new)


def section(text, marker):
    start = text.index(marker)
    return text[start:text.index("</section>", start) + len("</section>")]


def tool(text, identifier):
    """Change only the outer disclosure: nested answers stay closed."""
    start = re.search(r'<details(?: open)? id="' + re.escape(identifier) + r'">', text).start()
    depth = 0
    for tag in re.finditer(r'</?details\b[^>]*>', text[start:]):
        depth += -1 if tag.group().startswith('</') else 1
        if depth == 0:
            block = text[start:start + tag.end()]
            break
    else:
        raise ValueError("Unclosed demonstration " + identifier)
    heading = re.search(r'<summary><span>(.*?)</span><strong>(.*?)</strong></summary>', block)
    title = heading[2]
    label = heading[1]
    if identifier == "onde-3d":
        label = "Materiali 3D · C5"
    elif identifier == "prova-esame":
        label, title = "Quiz con correzione · C6", "Prima rispondi, poi segui i passaggi"
    elif identifier == "esercizi":
        label = "Esercizi con indizi · C2"
    block = block.replace(heading[0], f'<header class="tool-heading"><p class="label">{label}</p><h3 id="titolo-{identifier}">{title}</h3></header>', 1)
    block = re.sub(r'^<details(?: open)? id="[^"]+">', f'<article class="study-tool" id="{identifier}" aria-labelledby="titolo-{identifier}">', block)
    return block[:-len('</details>')] + '</article>'


def extend(site):
    page = site / "index.html"
    html = page.read_text()
    before = section(html, '<section class="diario-edizione"')
    html = replace_once(html, before, (ROOT / 'parti/diario.html').read_text().strip())
    before = section(html, '<section id="strumenti"')
    cards = '\n'.join(tool(before, identifier) for identifier in TOOLS)
    cards = replace_once(cards,
        'Due sorgenti fanno oscillare la superficie dell’acqua. Cambia vista sullo stesso istante del banco delle onde.',
        'Questa è un’anteprima del laboratorio 3D: due sorgenti fanno oscillare la superficie dell’acqua. Scegli fra due viste dello stesso istante.')
    cards = replace_once(cards, '<p>A pagina 72 trovi', '<a class="materiali-preview" href="#libro" aria-label="Sfoglia le tre pagine di esempio del manuale"><img loading="lazy" src="/assets/estratto-2.png" width="738" height="1080" alt="Pagina 73 del manuale, con lo schema del manometro a U."><span>Una pagina vera del manuale.<br><strong>Apri l’estratto di 3 pagine →</strong></span></a><p>A pagina 72 trovi')
    intro = (ROOT / 'parti/strumenti-intro.html').read_text().strip()
    html = replace_once(html, before, intro + '\n<div class="azioni-studio">\n' + cards + '\n</div>\n</section>')
    edits = {
        '<a href="#diario">Diario</a><a href="#strumenti">Strumenti</a><a href="#programma">Microcorsi</a><a href="#libro">Il libro</a>': '<a href="#programma">Microcorsi e prezzi</a><a href="#diario">Diario</a><a href="#onde-3d">Materiali 3D</a><a href="#prova-esame">Quiz</a><a href="#libro">Libro e PDF</a>',
        'Sfoglia il diario di un esercizio, cambia un dato in laboratorio e confronta la tua risposta con lo svolgimento. Puoi provare tutto qui.': 'Lezioni in diretta, quiz spiegati, laboratori 3D e un diario per riprendere i passaggi difficili. Guarda i materiali e prova gli esempi qui nella pagina.',
        'Prova gli strumenti ↓': 'Guarda 3D, quiz e materiali ↓',
        'Due giornate sui fluidi. Puoi rivedere il primo errore e il suggerimento usato per correggerlo.': 'Dieci giornate e quattro argomenti: ritrova i tentativi, gli aiuti registrati e i richiami ancora da svolgere.',
    }
    for old, new in edits.items():
        html = replace_once(html, old, new)
    html = html.replace('<details class="prova-corso"', '<details open class="prova-corso"')
    page.write_text(html)
    script = site / 'assets/vetrina.js'
    js = script.read_text()
    start, end = js.index('const host ='), js.index('\nfunction openExample()')
    js = js[:start] + (ROOT / 'parti/diario.js').read_text().strip() + '\n' + js[end:]
    js = replace_once(js, "  document.getElementById('lettura-guidata').addEventListener('toggle', e => {if (!e.target.open) cancel();});\n", '')
    # These tools are now visible articles and need no hash-triggered opening.
    js = js[:js.index('\nfunction openTool()')] + '\n'
    script.write_text(js)
    style = site / 'assets/offerta.css'
    css = style.read_text()
    prior = (ROOT.parent / 'diario-in-vetrina-20261211/parti/vetrina.css').read_text()
    css = replace_once(css, prior, '')
    css += '\n' + (ROOT / 'parti/visibili.css').read_text()
    style.write_text(css)
    for name in ADDED | {'assets/quaderno-esempio.js'}:
        shutil.copyfile(ROOT / 'public' / name, site / name)


def assemble(destination):
    baseline = (BASE / 'manifest.json').read_bytes()
    if hashlib.sha256(baseline).hexdigest() != BASE_MANIFEST:
        raise ValueError('Unexpected #432 baseline')
    subprocess.run([sys.executable, BASE / 'build.py', destination], check=True)
    if hashes(destination) != json.loads(baseline)['files']:
        raise ValueError('Previous package did not reproduce')
    extend(destination)


def build(destination):
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        site = Path(temp) / 'site'
        assemble(site)
        subprocess.run([sys.executable, ROOT / 'verify.py', site], check=True)
        site.rename(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true')
    parser.add_argument('site', type=Path)
    args = parser.parse_args()
    if args.verify:
        from verify import verify
        verify(args.site.resolve())
    else:
        build(args.site.resolve())
