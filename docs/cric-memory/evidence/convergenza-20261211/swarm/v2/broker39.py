"""Read-only broker: exact 39-file preview plus independently pinned source extracts."""
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit
import zipfile

def require(ok, why):
    if not ok: raise ValueError(why)


def safe_rel(value):
    p = PurePosixPath(value)
    require(value and not p.is_absolute() and '..' not in p.parts and '\\' not in value and str(p) == value, 'unsafe relative path')
    return p


class Parser(HTMLParser):
    """The same link/card inventory rules as the reviewed v2 control plane."""
    def __init__(self):
        super().__init__(); self.ids = set(); self.links = []; self.answers = 0; self.cards = 0
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('id'): self.ids.add(a['id'])
        if 'sample-answer' in a.get('class', '').split(): self.answers += 1
        if 'course' in a.get('class', '').split(): self.cards += 1
        for key in ('href', 'src', 'poster'):
            if a.get(key): self.links.append(a[key])


def sha(raw): return hashlib.sha256(raw).hexdigest()


def verify_zip(path, inventory):
    require(isinstance(inventory, dict) and inventory, 'empty approved inventory')
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None, 'bad archive CRC')
        require(len(z.namelist()) == len(set(z.namelist())), 'duplicate archive names')
        require(set(z.namelist()) == set(inventory), 'archive inventory mismatch')
        for name, digest in inventory.items():
            safe_rel(name)
            require(sha(z.read(name)) == digest, 'artifact hash mismatch: ' + name)


class Broker:
    def __init__(self, archive, manifest, mailbox=None):
        self.archive = Path(archive)
        self.spec = json.loads(Path(manifest).read_text())
        require(self.spec.get('schema') == 'cric.preview-review.39.v1', 'unreviewed manifest schema')
        self.base_sha = self.spec['baseSHA']
        require(len(self.base_sha) == 40 and all(c in '0123456789abcdef' for c in self.base_sha), 'bad source commit')
        self.files = self.spec['files']
        require(len(self.files) == 39, 'expected exactly 39 preview files')
        require('risorse/fisica-per-medicina.pdf' not in self.files, 'integral manual exposed')
        self.archive_digest = sha(self.archive.read_bytes())
        verify_zip(self.archive, self.files)
        review_name = self.spec['reviewArchive']
        safe_rel(review_name)
        require('/' not in review_name, 'review archive must be beside manifest')
        self.review = Path(manifest).parent / review_name
        require(sha(self.review.read_bytes()) == self.spec['reviewArchiveSha256'], 'review archive hash mismatch')
        self.review_files = self.spec['reviewFiles']
        verify_zip(self.review, self.review_files)
        require(set(self.review_files) == set(self.spec['provenance']), 'unattributed review source')
        self.integrity = self.audit_preview()
        # Reconstruct exact slices where possible. Extraction transforms retain
        # their source hash, tool and explicit limitations in the manifest.
        with zipfile.ZipFile(self.review) as z:
            for name, prov in self.spec['provenance'].items():
                require(bool(prov.get('observed_at')), 'undated review artifact')
                if prov.get('transform') == 'exact_unicode_slice':
                    source = z.read(prov['source'])
                    require(sha(source) == prov['source_sha256'], 'source snapshot hash mismatch')
                    derived = source.decode()[prov['character_start']:prov['character_end']].encode()
                    require(derived == z.read(name), 'review slice differs from source')

    def audit_preview(self):
        counts = []
        with zipfile.ZipFile(self.archive) as z:
            for name in ('index.html', 'diario/index.html'):
                p = Parser(); p.feed(z.read(name).decode())
                missing = []
                for link in p.links:
                    u = urlsplit(link)
                    if u.scheme or u.netloc: continue
                    if not u.path:
                        if u.fragment and u.fragment not in p.ids: missing.append(link)
                        continue
                    path = u.path.lstrip('/') if u.path.startswith('/') else str(PurePosixPath(name).parent / unquote(u.path))
                    path = path.rstrip('/')
                    if path and path not in self.files and path + '/index.html' not in self.files: missing.append(link)
                require(not missing, 'broken local links: ' + str(missing))
                require(not any('fisica-per-medicina.pdf' in x or 'notebook.google.com' in x or 'manuale.html' in x for x in p.links), 'restricted direct link')
                if name == 'index.html': require(p.answers == p.cards == 6, 'six examples missing')
                counts.append({'page': name, 'links': len(p.links), 'missing': missing, 'answers': p.answers})
        return {'pass': True, 'files':39, 'archiveSha256':self.archive_digest, 'pages': counts, 'browserTest':'NOT_RUN'}

    def tool(self, name, args):
        require(name == 'read_text', 'only assigned source reads are available to these reviewers')
        require(isinstance(args, dict) and set(args) == {'name','offset','length'}, 'invalid read fields')
        file = args['name']; safe_rel(file)
        require(file in self.review_files and file.startswith('review/'), 'not an approved review derivative')
        offset, length = args['offset'], args['length']
        require(type(offset) is int and type(length) is int and 0 <= offset < 1000000 and 1 <= length <= 12000, 'bad read slice')
        with zipfile.ZipFile(self.review) as z: raw = z.read(file)
        require(sha(raw) == self.review_files[file], 'review source changed')
        text = raw.decode(); prov = self.spec['provenance'][file]
        return {'name':file,'sha256':sha(raw),'offset':offset,'totalCharacters':len(text),'text':text[offset:offset+length], 'provenance':prov}
