#!/usr/bin/env python3
"""Check real local destinations and preserve the six reviewed scientific examples."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse, urljoin, unquote, parse_qs
from datetime import datetime
from zoneinfo import ZoneInfo
import argparse, json, re, hashlib

ROOT = Path(__file__).resolve().parent
SITE = ROOT / 'site'
arguments = argparse.ArgumentParser(description=__doc__)
arguments.add_argument('base', type=Path, help='Verified 39-file source site')
BASE = arguments.parse_args().base.resolve()

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path, self.ids, self.references, self.tags, self.duplicates = path, set(), [], [], []
        self.feed(path.read_text())
    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        self.tags.append((tag, attrs))
        if attrs.get('id'):
            if attrs['id'] in self.ids: self.duplicates.append(attrs['id'])
            self.ids.add(attrs['id'])
        for key in ('href', 'src', 'srcset'):
            if key in attrs: self.references.append((tag, key, attrs[key]))

pages = {f: Page(f) for f in SITE.rglob('*.html')}
errors, local_links, external_links, facts = [], [], [], []
for path, page in pages.items():
    route = '/' + path.relative_to(SITE).as_posix().removesuffix('index.html')
    if page.duplicates: errors.append([route, 'duplicate ids', page.duplicates])
    if sum(t == 'h1' for t, _ in page.tags) != 1: errors.append([route, 'expected one h1'])
    if any(t in ('video', 'audio') for t, _ in page.tags): errors.append([route, 'unwanted spoken-media element'])
    canonical = [a['href'] for t, a in page.tags if t == 'link' and a.get('rel') == 'canonical']
    if canonical != ['https://cric.studio' + route]: errors.append([route, 'canonical origin', canonical])
    for tag, key, raw in page.references:
        url = urlparse(raw)
        if url.scheme or url.netloc:
            external_links.append({'from': route, 'tag': tag, 'to': raw})
            if url.netloc == 'quaderni-ardesia-cric.vercel.app': errors.append([route, 'full student-app link', raw])
            continue
        resolved = urlparse(urljoin(route, raw))
        target = SITE / unquote(resolved.path).lstrip('/')
        if target.is_dir(): target /= 'index.html'
        if not target.is_file(): errors.append([route, 'missing local file', raw])
        elif resolved.fragment and target.suffix == '.html' and unquote(resolved.fragment) not in pages[target].ids:
            errors.append([route, 'missing fragment', raw])
        local_links.append({'from': route, 'to': raw})

courses = json.loads((ROOT / 'courses.json').read_text())['courses']
base = (BASE / 'index.html').read_text()
scientific = []
for course in courses:
    text = (SITE / 'prove' / course['id'] / 'index.html').read_text()
    # Exact preserved source, except the purely navigational details summary.
    question = '<p class="question">' + course['questionHtml'] + '</p>'
    answer_original = course['answerHtml'].replace('Apri la spiegazione completa', 'Segui la spiegazione')
    unchanged = question in base and question in text and answer_original in base and course['answerHtml'] in text
    scientific.append({'id': course['id'], 'questionAndExplanationUnchanged': unchanged})
    if not unchanged: errors.append([course['id'], 'scientific sample changed'])
    relevant = [x for x in external_links if x['from'] == f"/prove/{course['id']}/" and urlparse(x['to']).netloc == 'wa.me']
    if len(relevant) != 1: errors.append([course['id'], 'expected one contextual contact'])
    else:
        message = parse_qs(urlparse(relevant[0]['to']).query).get('text', [''])[0]
        for expected in [course['code'], str(course['priceEUR']) + ' €', str(course['meetings']) + ' incontri da 90 minuti', str(course['hours']) + ' ore', 'materiali inclusi']:
            if expected not in message: errors.append([course['id'], 'contact condition missing', expected])
    expected_price = 55 if course['id'] == 'c6' else 39
    expected_hours = 9 if course['id'] == 'c6' else 6
    if course['priceEUR'] != expected_price or course['hours'] != expected_hours: errors.append([course['id'], 'offer differs from user confirmation'])
    facts.append({'course': course['id'], 'priceEUR': course['priceEUR'], 'hours': course['hours'], 'contextualContactCount': len(relevant)})

for path in ('assets/anteprima.js', 'estratto-fluidi.pdf', 'assets/estratto-1.png', 'assets/estratto-2.png', 'assets/estratto-3.png'):
    if (SITE/path).read_bytes() != (BASE/path).read_bytes(): errors.append([path, 'verified reader or original excerpt changed'])
files = sorted(p.relative_to(SITE).as_posix() for p in SITE.rglob('*') if p.is_file())
if any(p.endswith(('.mp4', '.vtt', '.mp3')) for p in files): errors.append(['unexpected media file'])
pdfs = [p for p in files if p.endswith('.pdf')]
if pdfs != ['estratto-fluidi.pdf']: errors.append(['unexpected PDF files', pdfs])
manifest = json.loads((ROOT / 'manifest.json').read_text())
if set(manifest['files']) != set(files): errors.append(['manifest membership differs'])
for path, expected in manifest['files'].items():
    if hashlib.sha256((SITE/path).read_bytes()).hexdigest() != expected: errors.append([path, 'manifest hash differs'])
report = {'observedAt': datetime.now(ZoneInfo('Europe/Rome')).isoformat(), 'sourceCommit': manifest['baseSourceCommit'],
          'scope': 'Static routes/assets/fragments; exact six sample text; confirmed offers and contextual contact URLs; public-preview allowlist. Does not verify external destinations or browser rendering.',
          'htmlPages': len(pages), 'siteFiles': len(files), 'localReferences': local_links, 'externalReferences': external_links,
          'scientificSamples': scientific, 'offers': facts, 'pdfs': pdfs, 'errors': errors, 'status': 'PASS' if not errors else 'FAIL'}
(ROOT/'static-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
print(json.dumps({'status': report['status'], 'pages': len(pages), 'files': len(files), 'localReferences': len(local_links), 'sampleTextsUnchanged': sum(x['questionAndExplanationUnchanged'] for x in scientific), 'errors': errors},ensure_ascii=False))
raise SystemExit(bool(errors))
