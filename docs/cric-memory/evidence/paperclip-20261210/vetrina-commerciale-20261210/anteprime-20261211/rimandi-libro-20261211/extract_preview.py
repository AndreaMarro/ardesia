#!/usr/bin/env python3
"""Extract the three reviewed pages and retain only destinations available in the sample."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import argparse, hashlib, json
import fitz

SOURCE_SHA256 = 'daaaf53051429530eb7849e30d63f98748efb21478922c43fc60e2a0b4b063fe'
SOURCE_TEX_SHA256 = '915ee1c6c695b2c9d0e698e3b97eebae6915c8880bffd7fea68b3daf3e88db27'
PAGES = [71, 72, 73]
PUBLIC_SOURCES = {
    'https://pressbooks.bccampus.ca/collegephysics/chapter/variation-of-pressure-with-depth-in-a-fluid/',
    'https://pressbooks.bccampus.ca/collegephysics/chapter/gauge-pressure-absolute-pressure-and-pressure-measurement/',
    'https://pressbooks.bccampus.ca/collegephysics/chapter/pascals-principle/',
}
TITLES = ['Stevino e la scelta dello zero', 'Due colonne per misurare la pressione', 'Pascal e il costo del guadagno di forza']
args = argparse.ArgumentParser(description=__doc__)
args.add_argument('source', type=Path)
args.add_argument('destination', type=Path)
options = args.parse_args()
source_path, destination = options.source.resolve(), options.destination.resolve()
if destination.exists():
    raise SystemExit('Choose a new extraction directory; existing files are not overwritten')
if hashlib.sha256(source_path.read_bytes()).hexdigest() != SOURCE_SHA256:
    raise SystemExit('Source PDF differs from the independently reviewed candidate')
destination.mkdir(parents=True)
assets = destination / 'assets'
assets.mkdir()
source = fitz.open(source_path)
assert len(source) == 233
sample = fitz.open()
sample.insert_pdf(source, from_page=PAGES[0], to_page=PAGES[-1], links=False, annots=False)
retained, omitted = [], []
for index, source_index in enumerate(PAGES):
    page = sample[index]
    for link in source[source_index].get_links():
        record = {'printedPage': source_index + 1, 'sourceKind': link['kind'], 'sourceNamedDestination': link.get('nameddest'),
                  'sourceTargetPage': link.get('page', -1) + 1 if 'page' in link else None, 'uri': link.get('uri')}
        if link.get('uri') in PUBLIC_SOURCES:
            page.insert_link({'kind': fitz.LINK_URI, 'from': link['from'], 'uri': link['uri']})
            retained.append({**record, 'type': 'public external source in English'})
        elif link.get('page') in PAGES:
            target_index = PAGES.index(link['page'])
            page.insert_link({'kind': fitz.LINK_GOTO, 'from': link['from'], 'page': target_index, 'to': fitz.Point(0, 0), 'zoom': 0})
            retained.append({**record, 'type': 'included page', 'excerptTargetPage': target_index + 1})
        else:
            omitted.append({**record, 'reason': 'Destination outside the three-page public sample; printed text retained, active annotation omitted'})
sample.set_toc([[1, title, index + 1] for index, title in enumerate(TITLES)])
sample.set_metadata({'title': 'Fisica per Medicina — anteprima Fluidi', 'author': 'Andrea Marro',
                     'subject': 'Tre pagine originali 72–74 con descrizioni delle fonti. Edizione di anteprima: 11 dicembre 2026.',
                     'keywords': 'Cric, Fluidi, Stevino, manometro, Pascal, anteprima', 'creator': 'PyMuPDF extraction of reviewed source pages'})
sample.xref_set_key(sample.pdf_catalog(), 'Lang', '(it-IT)')
pdf_path = destination / 'estratto-fluidi.pdf'
sample.save(pdf_path, garbage=4, deflate=True, clean=True, no_new_id=True)
sample.close()
sample = fitz.open(pdf_path)
assert len(sample) == 3 and not sample.embfile_names()
active, renders = [], []
for index, source_index in enumerate(PAGES):
    page = sample[index]
    assert page.get_text() == source[source_index].get_text(), 'Text differs after extraction'
    pixels = page.get_pixmap(matrix=fitz.Matrix(1.7, 1.7), alpha=False)
    source_pixels = source[source_index].get_pixmap(matrix=fitz.Matrix(1.7, 1.7), alpha=False)
    assert pixels.samples == source_pixels.samples, 'Rendered pixels differ from the reviewed source'
    png = assets / f'estratto-{index + 1}.png'
    pixels.save(png)
    renders.append({'file': png.relative_to(destination).as_posix(), 'printedPage': source_index + 1,
                    'width': pixels.width, 'height': pixels.height, 'sha256': hashlib.sha256(png.read_bytes()).hexdigest(),
                    'textEqualToSource': True, 'pixelsEqualToSource': True})
    for link in page.get_links():
        if link['kind'] == fitz.LINK_GOTO:
            assert 0 <= link['page'] < 3
            active.append({'excerptPage': index + 1, 'kind': 'internal', 'targetPage': link['page'] + 1, 'targetPoint': list(link['to'])})
        elif link['kind'] == fitz.LINK_URI:
            assert link['uri'] in PUBLIC_SOURCES
            active.append({'excerptPage': index + 1, 'kind': 'public external source in English', 'uri': link['uri']})
        else:
            raise AssertionError(f'Unexpected active link kind {link["kind"]}')
assert sum(link['kind'] == 'internal' for link in active) == 6
assert sum(link['kind'] == 'public external source in English' for link in active) == 3
assert len(omitted) == 27
report = {'recordedAt': datetime.now(ZoneInfo('Europe/Rome')).isoformat(), 'timezone': 'Europe/Rome', 'status': 'PASS',
          'engine': f'PyMuPDF {fitz.VersionBind}', 'sourcePDFSHA256': SOURCE_SHA256, 'sourceTEXSHA256': SOURCE_TEX_SHA256,
          'sourcePages': len(source), 'printedPages': [72, 73, 74], 'excerptPages': len(sample),
          'excerptBytes': pdf_path.stat().st_size, 'excerptSHA256': hashlib.sha256(pdf_path.read_bytes()).hexdigest(),
          'metadata': sample.metadata, 'language': sample.xref_get_key(sample.pdf_catalog(), 'Lang'), 'bookmarks': sample.get_toc(),
          'embeddedFiles': sample.embfile_names(), 'retainedSourceLinks': retained, 'omittedSourceLinks': omitted,
          'activeLinksAfterReopening': active, 'renders': renders,
          'fullManualIncluded': False, 'coverIncludedOrChanged': False,
          'scope': 'Only the three reviewed pages, with identical text and pixels; link annotations restricted to these pages and three unchanged public sources. No visual or scientific claim about the other 230 pages; no browser PDF-reader click test.'}
(destination / 'extraction-receipt.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'status': 'PASS', 'pages': 3, 'excerptSHA256': report['excerptSHA256'], 'internalLinks': 6, 'externalLinks': 3, 'omittedLinks': 27, 'renderFiles': renders}, ensure_ascii=False))
