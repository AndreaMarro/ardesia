"""Assemble the public CRIC site and verify it against the previous edition."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urljoin, urlsplit

sys.dont_write_bytecode = True
from onde import experiment

ROOT = Path(__file__).resolve().parent
ARCHIVE = (ROOT.parents[1] / 'docs/cric-memory/evidence/paperclip-20261210'
           / 'vetrina-commerciale-20261210/anteprime-20261211')
BASE = ARCHIVE / 'orientamento-appelli-20261212' / 'build.py'
sys.path.insert(0, str(ARCHIVE / 'diario-in-vetrina-20261211'))
from verify import Page
sys.path.pop(0)

FLOW_STYLE = 'assets/tubi.css'
HOME_STYLE = 'assets/home-mobile.css'
STYLES = (FLOW_STYLE, HOME_STYLE)
BOOK = ('estratto-fluidi.pdf', 'assets/estratto-1.png', 'assets/estratto-2.png',
        'assets/estratto-3.png', 'assets/estratto-pagina-73.webp')
BOOK_PREVIOUS = ARCHIVE / 'rimandi-libro-20261211' / 'overlay'
OLD_HERO = ARCHIVE / 'offerta-20261211' / 'site'
TEXT_LINK = '<a class="line" href="/materiali/#esempi-fluidi">Leggi i tre esempi e le figure in formato testo →</a>'
PROGRAM = '<a class="line" href="#programma">Confronta i microcorsi e i prezzi <span aria-hidden="true">→</span></a>'
FLUIDS_SOURCE = 'https://openstax.org/books/college-physics-2e/pages/12-4-viscosity-and-laminar-flow-poiseuilles-law'
NOTEBOOK_HELP = 'https://support.google.com/gemininotebook/answer/16322204?hl=it'
FLOW_PATH = '/prove/c2/#tubi-c2'
FLOW_LINK = f'<a class="line" href="{FLOW_PATH}">Confronta la portata in due tubi <span aria-hidden="true">→</span></a>'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def original(*args):
    subprocess.run([sys.executable, '-B', str(BASE), *args], check=True)


def replacements(site):
    home = (site / 'index.html').read_text(encoding='utf-8')
    match = re.search(r'<nav aria-label="Navigazione principale">.*?</nav>', home, re.S)
    require(match, 'Missing primary navigation')
    nav = match.group()
    drawer = '<details class="edition-menu"><summary>Indice</summary>' + nav + '</details>'
    lead = '    <p class="editorial-lead">'
    mobile_lead = '    <p class="phone-offer intro">Per il secondo appello, ripassa con quiz spiegati, laboratori 3D e un diario degli errori.</p>'
    included = '    <p class="edition-included">Materiali inclusi in ogni microcorso.</p>'
    actions = (ROOT / 'azioni-home.html').read_text(encoding='utf-8').rstrip()

    note = '<p class="diario-fonte">Qui la scelta vale soltanto per la dimostrazione.</p>'
    wave_end = '</fieldset>\n    </article>\n<article class="study-tool" id="prova-esame"'
    lab_end = 'e viscosità di 4 mPa·s.</p>'
    c2_deduces = 'La pressione sulla superficie contribuisce a entrambe le letture e si elimina nella loro differenza.</p></li></ol></details></details>'
    sheet = '<link rel="stylesheet" href="/assets/offerta.css">'
    next_lesson = '<section class="wrap trial-next"'
    fragment = (ROOT / 'tubi.html').read_text(encoding='utf-8').strip()
    reader = (ROOT / 'esempi-fluidi.html').read_text(encoding='utf-8').strip()
    sources = '<section class="wrap source-preview" id="fonti"'
    book_intro = 'Questa anteprima presenta la legge di Stevino, il manometro a U e il principio di Pascal.</p>'
    notebook_claim = ('<p>I notebook raccolgono i materiali per argomento. Ecco un caso verificato nel notebook dei fluidi: '
                      'con due tubi identici e la stessa differenza di pressione, passa più liquido in serie o in parallelo?</p>')
    notebook_note = ('<p>Questa anteprima contiene un riepilogo statico di un confronto sui tubi. Non apre NotebookLM e non dà '
                     'accesso alle fonti complete dei quaderni. La prova pubblica C2 presenta dati, ipotesi e passaggi in italiano.</p>')
    notebook_source = ('<details class="risposta-corta"><summary>Che cosa sostiene la fonte?</summary><p>La dispensa C2 descrive la stessa '
                       'portata e la somma delle cadute di pressione in serie. In parallelo la caduta è comune e le portate dei rami si '
                       'sommano. Da queste regole si ricava il fattore quattro.</p></details>')
    public_source = (f'<details class="risposta-corta"><summary>Quale fonte pubblica leggere?</summary><p>La legge di Poiseuille e il '
                     f'moto laminare sono spiegati in College Physics 2e, sezione 12.4 (in inglese): <a href="{FLUIDS_SOURCE}" '
                     'rel="noopener">Apri la fonte pubblica OpenStax</a>.</p></details>')
    access_note = (f'<p>Per i notebook resi pubblici tramite link, Google richiede un account Google; quelli con accesso limitato richiedono '
                   f'i permessi impostati dal proprietario. Qui non è fornito alcun link personale. <a href="{NOTEBOOK_HELP}" rel="noopener">'
                   'Leggi la guida ufficiale alla condivisione</a>.</p>')
    public_cta = (f'<a class="line" href="{FLOW_PATH}">Leggi la prova pubblica C2 sui tubi '
                  '<span aria-hidden="true">→</span></a>')
    return {
        'index.html': [
            (sheet, sheet + f'<link rel="stylesheet" href="/{HOME_STYLE}">', 1),
            (nav, nav + drawer, 1),
            (lead, mobile_lead + '\n' + lead, 1),
            (included, included + '\n' + actions, 1),
            ('aria-label="Sfoglia le pagine 72–74 del manuale"', 'aria-labelledby="didascalia-manuale"', 1),
            ('<span class="specimen-caption">', '<span class="specimen-caption" id="didascalia-manuale">', 1),
            ('aria-label="Sfoglia le tre pagine di esempio del manuale"', 'aria-labelledby="didascalia-estratto"', 1),
            ('<span>Una pagina vera del manuale.', '<span id="didascalia-estratto">Una pagina del manuale.', 1),
            ('Pagina 73 del manuale, con lo schema del manometro a U.', 'Pagina 73 del manuale, con due manometri a U a confronto.', 1),
            ('Pagina 73 del manuale: il dislivello delle colonne rivela una differenza di pressione.', 'Nel primo manometro il livello lato gas è più basso, nel secondo è più alto.', 1),
            ('Lo schema di pagina 73 mostra quale dislivello misurare. Puoi leggerne la figura prima di passare a Pascal.',
             'Nel primo schema il liquido è più basso sul lato del gas e il gas preme più dell’aria. Nel secondo i livelli sono invertiti e il gas preme meno dell’aria.', 1),
            ('Il dislivello consente di confrontare le pressioni applicate ai due rami. Con lo stesso liquido, a un dislivello maggiore corrisponde una differenza di pressione maggiore.',
             'Leggi la freccia verticale fra le due superfici. Il ramo con il livello più basso è quello a pressione maggiore. Invertendo i livelli cambia il segno della differenza fra la pressione del gas e quella dell’aria.', 1),
            (book_intro, book_intro + '<p>' + TEXT_LINK + '</p>', 1),
            ('<p class="label">Notebook e fonti</p><h3 id="titolo-fonti-notebook">Segui una domanda fino alla fonte</h3>',
             '<p class="label">Notebook e fonti</p><h3 id="titolo-fonti-notebook">Un riepilogo pubblico sui tubi</h3>', 1),
            (notebook_claim, notebook_note, 1),
            (notebook_source, public_source, 1),
            ('\n    </article>\n<article class="study-tool" id="letture"',
             '\n    ' + access_note + '\n    ' + public_cta + '\n    </article>\n<article class="study-tool" id="letture"', 1),
            ('<a class="btn" href="#fonti-notebook">Prova il notebook dei fluidi <span aria-hidden="true">→</span></a>',
             f'<a class="btn" href="{FLOW_PATH}">Leggi la prova pubblica C2 sui tubi <span aria-hidden="true">→</span></a>', 1),
            (note, note + '\n        ' + PROGRAM, 1),
            (wave_end, '</fieldset>' + experiment() + '\n    </article>\n<article class="study-tool" id="prova-esame"', 1),
            ('Cambia il raggio lasciando invariata la pressione.', 'Cambia il raggio mantenendo la stessa differenza di pressione fra le estremità del tubo.', 1),
            (lab_end, lab_end + '\n      ' + FLOW_LINK, 1),
            (c2_deduces, c2_deduces + FLOW_LINK, 1),
        ],
        'materiali/index.html': [
            ('L’estratto pubblico mostra Stevino, il manometro a U e Pascal: tre pagine autentiche con i loro riferimenti.</p>',
             'L’estratto del 12 dicembre presenta tre pagine del manuale dedicate a Stevino, al manometro a U e a Pascal.</p>' + TEXT_LINK, 1),
            (sources, reader + '\n' + sources, 1),
        ],
        'prove/c2/index.html': [
            ('Prova un esercizio di Fluidi e leggi tutti i passaggi.', 'Confronta pressioni e portate. Prova gli esercizi e segui tutti i passaggi.', 2),
            (sheet, sheet + f'<link rel="stylesheet" href="/{FLOW_STYLE}">', 1),
            ('Questa prova mostra un solo esempio del microcorso. Puoi leggerla senza registrarti; qui non viene salvato un tentativo personale.',
             'Le due prove si possono svolgere senza registrazione. Le scelte valgono solo per questa anteprima.</p><p><a class="line" href="#tubi-c2">Passa al confronto tra i tubi →</a>', 1),
            (next_lesson, fragment + '\n' + next_lesson, 1),
        ],
    }


def transform(site, reverse=False):
    for name, changes in replacements(site).items():
        path = site / name
        value = path.read_bytes().decode('utf-8')
        for before, after, count in (reversed(changes) if reverse else changes):
            old, new = (after, before) if reverse else (before, after)
            require(value.count(old) == count, f'{name}: expected {count} occurrence(s) of {old[:75]!r}')
            value = value.replace(old, new)
        path.write_bytes(value.encode('utf-8'))


def file_hashes(site):
    return {p.relative_to(site).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(site.rglob('*')) if p.is_file()}


def check_pages(site):
    # The historical parser also rejects duplicate IDs, forms and inline handlers.
    pages = {p.relative_to(site).as_posix(): Page(p) for p in site.rglob('*.html')}
    for name, page in pages.items():
        route = '/' + name.removesuffix('index.html')
        require(page.headings == 1, f'{name}: expected one h1')
        for tag, attr, ref in page.refs:
            address = urlsplit(urljoin(route, ref))
            if address.scheme or address.netloc:
                continue  # baseline comparison below pins the existing external links
            target = site / unquote(address.path).lstrip('/')
            if target.is_dir():
                target = target / 'index.html'
            require(target.resolve().is_relative_to(site.resolve()) and target.is_file(), f'{name}: unresolved {ref}')
            if address.fragment and target.suffix == '.html':
                key = target.relative_to(site).as_posix()
                require(unquote(address.fragment) in pages[key].ids, f'{name}: missing target {ref}')
    for name in ('index.html', 'prove/c2/index.html'):
        page = pages[name]
        expected = ['/assets/anteprima.js', '/assets/offerta.js']
        if name == 'index.html':
            expected.append('/assets/vetrina.js')
        require(page.scripts == expected, f'{name}: unexpected script')
    require({'tubi-c2'} <= pages['prove/c2/index.html'].ids, 'Missing fluid mechanics module')
    require('onde-previsione' in pages['index.html'].ids, 'Missing wave comparison')
    return pages


def verify(site, negatives=False):
    require(site.is_dir() and not site.is_symlink() and not any(p.is_symlink() for p in site.rglob('*')),
            'Expected an ordinary public site directory with no symlinks')
    actual = check_pages(site)
    home_html = (site / 'index.html').read_text(encoding='utf-8')
    require(all(f'id="prova-c{course}"' in home_html for course in range(1, 7)),
            'Home must retain all six public course examples')
    cta = (f'<a class="btn" href="{FLOW_PATH}">Leggi la prova pubblica C2 sui tubi '
           '<span aria-hidden="true">→</span></a>')
    require(cta in home_html and 'Prova il notebook dei fluidi' not in home_html,
            'Notebook CTA must lead to the public C2 example')
    require('notebooklm.google.com' not in home_html.lower(), 'Private NotebookLM URL in home')
    require('non apre notebooklm' in home_html.lower() and NOTEBOOK_HELP in home_html,
            'NotebookLM preview and access requirements are unclear')
    for name in STYLES:
        css = (ROOT / Path(name).name).read_bytes()
        require((site / name).read_bytes() == css, f'{name}: unexpected stylesheet')
        require(b'@import' not in css.lower() and b'url(' not in css.lower(), f'{name}: unexpected stylesheet resource')
    with tempfile.TemporaryDirectory() as temp:
        restored = Path(temp) / 'site'
        shutil.copytree(site, restored, symlinks=True)
        transform(restored, reverse=True)
        for name in STYLES:
            (restored / name).unlink()
        for name in BOOK:
            require((site / name).read_bytes() == (ROOT / 'estratto' / name).read_bytes(),
                    f'{name}: unexpected excerpt asset')
            original_root = OLD_HERO if name.endswith('.webp') else BOOK_PREVIOUS
            shutil.copyfile(original_root / name, restored / name)
        for name in ('index.html', 'prove/c2/index.html', 'materiali/index.html'):
            def external(page):
                return sorted((tag, attr, ref) for tag, attr, ref in page.refs if urlsplit(ref).netloc or urlsplit(ref).scheme)
            expected = external(Page(restored / name))
            if name == 'prove/c2/index.html':
                expected.append(('a', 'href', FLUIDS_SOURCE))
            if name == 'index.html':
                expected.extend([('a', 'href', FLUIDS_SOURCE), ('a', 'href', NOTEBOOK_HELP)])
            require(external(actual[name]) == sorted(expected), f'{name}: unexpected external destination')
        original('--counterproof' if negatives else '--verify', restored)
    hashes = file_hashes(site)
    require(hashes == json.loads((ROOT / 'manifest.json').read_text())['files'], 'Public package differs from the release manifest')
    print(f'PASS {len(hashes)} public files, course links, original diary and public boundary')



def verify_edition_changes(site):
    """Check that the validator rejects damage to the newly published material."""
    with tempfile.TemporaryDirectory() as temp:
        probe = Path(temp) / 'site'
        shutil.copytree(site, probe)
        cases = [
            ('index.html', '<a class="btn" href="/prove/c2/#tubi-c2">Leggi la prova pubblica C2 sui tubi <span aria-hidden="true">→</span></a>'.encode(),
             '<a class="btn" href="#fonti-notebook">Prova il notebook dei fluidi</a>'.encode(), 'false NotebookLM promise'),
            ('index.html', NOTEBOOK_HELP.encode(), b'https://notebooklm.google.com/notebook/example', 'private NotebookLM destination'),
            ('index.html', b'href="/prove/c2/#esercizio">Prova un esercizio sui fluidi',
             b'href="/prove/c2/#assente">Prova un esercizio sui fluidi', 'mobile exercise destination'),
            ('prove/c2/index.html', b'r="57.6"', b'r="72"', 'drawing scale'),
            ('prove/c2/index.html', b'M90 55 H420 M220 215 H550',
             b'M90 55 H420 M220 215 H550 M90 55 V215 H220', 'unresisted inlet to outlet connection'),
            ('index.html', 'Prova in opposizione · 180°'.encode(), 'Prova in opposizione · 90°'.encode(), 'wave phase'),
            ('estratto-fluidi.pdf', None, b'changed excerpt', 'reviewed excerpt'),
        ]
        for name, old, new, label in cases:
            target = probe / name
            original_bytes = target.read_bytes()
            if old is not None:
                require(original_bytes.count(old) == 1, f'{name}: intended counterproof target is ambiguous')
            target.write_bytes(original_bytes.replace(old, new) if old is not None else new)
            try:
                verify(probe)
            except ValueError:
                print(f'PASS rejected change to {label}')
            else:
                raise ValueError(f'Unsupported change accepted: {label}')
            finally:
                target.write_bytes(original_bytes)


def build(site, write_manifest=False):
    require(not site.exists() and not site.is_symlink(), 'Choose a new output directory')
    site.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=site.parent) as temp:
        candidate = Path(temp) / 'site'
        original(candidate)
        transform(candidate)
        for name in STYLES:
            shutil.copyfile(ROOT / Path(name).name, candidate / name)
        for name in BOOK:
            shutil.copyfile(ROOT / 'estratto' / name, candidate / name)
        if write_manifest:
            (ROOT / 'manifest.json').write_text(json.dumps({'files': file_hashes(candidate)}, indent=2) + '\n')
        verify(candidate)
        candidate.rename(site)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument('--verify', action='store_true')
    flags.add_argument('--counterproof', action='store_true')
    flags.add_argument('--write-manifest', action='store_true')
    parser.add_argument('site', type=Path)
    args = parser.parse_args()
    if args.counterproof or args.verify:
        verify(args.site, args.counterproof)
        if args.counterproof:
            verify_edition_changes(args.site)
    else:
        build(args.site.absolute(), args.write_manifest)
