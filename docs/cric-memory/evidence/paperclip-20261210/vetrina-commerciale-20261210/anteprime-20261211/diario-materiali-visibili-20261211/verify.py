"""Check the exact public package and reject rehashed boundary violations."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit
from build import ADDED, BASE, CHANGED, ROOT, TOOLS, hashes


def previous_parser():
    # Reuse the established public HTML parser without replacing its gates.
    saved = sys.modules.pop('build', None)
    source = ROOT.parent / 'diario-in-vetrina-20261211'
    sys.path.insert(0, str(source))
    try:
        spec = importlib.util.spec_from_file_location('public_diary_parser', source / 'verify.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.pop(0)
        sys.modules.pop('build', None)
        if saved:
            sys.modules['build'] = saved


base = previous_parser()
require = base.require
SOURCE_PINS = {
    'assets/quaderno-esempio.js': '5c796a09b3ac6b09ca65abc9fa19978b3267e91d70f866bfb69162794df4625e',
    'assets/quaderno-esempio.css': '0e3d38c6d9afcc0ebf2cb16b92e89b838b852102f8b0ff51672b0d6875f29473',
    'assets/baskervville0.woff2': '92a42504be0b5e5493e5dd09d67ca400720a50c1bc5c9fcea8ef83ceae793c23',
}


class Page(base.Page):
    def __init__(self, path):
        self.visible_tools = set()
        super().__init__(path)

    def handle_starttag(self, tag, attrs):
        super().handle_starttag(tag, attrs)
        attrs = dict(attrs)
        if attrs.get('id') in TOOLS:
            require(tag == 'article' and 'hidden' not in attrs and 'style' not in attrs,
                    'Primary demonstration must remain a visible article')
            self.visible_tools.add(attrs['id'])


def verify(site, manifest=None):
    site = Path(site).resolve()
    original = json.loads((BASE / 'manifest.json').read_text())['files']
    actual = hashes(site)
    require(set(actual) == set(original) | ADDED, 'Unexpected public file')
    require(not any(p.is_symlink() for p in site.rglob('*')), 'Symlink')
    require(all(actual[k] == v for k, v in SOURCE_PINS.items()), 'Original renderer, stylesheet or italic font differs')
    for name in ('assets/onde-pianta.webp', 'assets/onde-sezione.webp'):
        require(actual[name] == original[name], 'Approved scene crops differ')
    require({k for k in original if actual[k] != original[k]} == CHANGED, 'Unexpected changed files')
    require(actual == (manifest or json.loads((ROOT / 'manifest.json').read_text())['files']), 'Manifest SHA mismatch')
    require([k for k in actual if k.endswith('.pdf')] == ['estratto-fluidi.pdf'], 'Unexpected PDF')
    pages = {name: Page(site / name) for name in actual if name.endswith('.html')}
    require(len(pages) == 9, 'Public page inventory')
    actions = {}
    for name, p in pages.items():
        actions[name] = sorted(ref for tag, attr, ref in p.refs if tag == 'a' and attr == 'href' and urlsplit(ref).hostname)
        route = '/' + name.removesuffix('index.html')
        require(p.headings == 1, 'Missing or duplicate h1')
        expected = ['/assets/anteprima.js', '/assets/offerta.js']
        if name == 'index.html':
            expected.append('/assets/vetrina.js')
        require(p.scripts == expected, 'Script inventory')
        for tag, attr, ref in p.refs:
            u = urlsplit(urljoin(route, ref))
            if u.scheme or u.netloc:
                require(u.scheme == 'https' and u.hostname in base.HOSTS and not u.username and not u.port,
                        'External origin or scheme is not permitted')
                require(tag == 'a' or (tag == 'link' and u.hostname == 'cric.studio'), 'External load')
                continue
            target = (site / unquote(u.path).lstrip('/')).resolve()
            if target.is_dir():
                target /= 'index.html'
            require(target.is_relative_to(site) and target.is_file(), 'Missing or out-of-scope target')
            if u.fragment and target.suffix == '.html':
                require(unquote(u.fragment) in pages[target.relative_to(site).as_posix()].ids, 'Missing local fragment')
    encoded = json.dumps(actions, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()
    require(hashlib.sha256(encoded).hexdigest() == 'b1b7316e5b5a6b3a87518e813b3aca24ae04720381c6e4f1e4017f4477e1c177',
            'External action inventory')
    home = (site / 'index.html').read_text()
    required = base.EXPECTED_IDS | {f'prova-c{i}' for i in range(1, 7)} | set(TOOLS)
    require(required <= pages['index.html'].ids and pages['index.html'].journal == 1, 'Missing local demonstration')
    require(pages['index.html'].visible_tools == set(TOOLS), 'Missing visible demonstration')
    require(not any(s in home for s in ('studente.html', 'notebooklm.google.com', '/api/', base.APP_HOST)), 'Private route')
    js = (site / 'assets/vetrina.js').read_text()
    require(not re.search(r'\b(fetch|XMLHttpRequest|WebSocket|sendBeacon|localStorage|sessionStorage|document\.cookie)\b|https?://', js),
            'Unexpected network or data capability')
    imports = re.findall(r'\bimport\b[^;]*;', js)
    require(imports == ["import {mountBook, sample} from './quaderno-esempio.js';"], 'Unexpected JS import')
    require('mountBook(notebook, {rows: examples, now, example: true})' in js and 'rows.map(' in js,
            'Complete synthetic diary must remain in example mode')
    require('voice.localService === true' in js and 'phrase.voice = voice;' in js and 'if (!voice || !stop.hidden) return;' in js,
            'Missing local-only voice constraint')
    require(hashlib.sha256(js.encode()).hexdigest() == 'b89ccd0788d4f4ad4060d5ef93449adee4eb1614de54c6cfdd3e5fa3a1a2dde1',
            'Approved demo adapter differs: complete example rows and local controls are pinned')
    for name in actual:
        if not name.endswith('.css'):
            continue
        css = (site / name).read_text()
        require(not re.search(r'@import\b', css, re.I), 'Unexpected CSS import')
        for match in re.finditer(r'url\(([^)]+)\)', css, re.I):
            ref = match[1].strip().strip('"\'')
            u = urlsplit(urljoin('/' + name, ref))
            require(not (u.scheme or u.netloc or u.query), 'External CSS resource')
            target = (site / unquote(u.path).lstrip('/')).resolve()
            require(target.is_relative_to(site) and target.is_file(), 'Missing or out-of-scope CSS resource')
    print('PASS 34 public files, 29 unchanged, pinned original diary and italic font, 9 visible demonstrations, 0 app links')


if __name__ == '__main__':
    verify(Path(sys.argv[1]).resolve())
