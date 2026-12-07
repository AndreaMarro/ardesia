"""Review annotations stay on generated pages, with intact source provenance."""
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import review_assets


HTML = '<!doctype html><html><body><main>Velocità: Δx/Δt</main></body></html>\n'.encode()
SCRIPT = b'<script type="module" src="/daiana/pagina.js"></script>'


class ReviewPageBootstrap(unittest.TestCase):
    def test_external_module_preserves_original_bytes_and_is_idempotent(self):
        # A mention in a comment must not suppress the real executable module.
        source = HTML.replace(b'<main>', b'<!-- ' + SCRIPT + b' --><main>')
        served = review_assets.augment_review_html(source)
        self.assertEqual(served.replace(b'\n' + SCRIPT + b'\n', b'', 1), source)
        self.assertEqual(review_assets.augment_review_html(served), served)
        self.assertEqual(served.count(SCRIPT), 2)  # one comment, one actual module
        self.assertLess(served.rfind(SCRIPT), served.index(b'</body>'))
        existing = HTML.replace(b'</body>', b"<script src='/daiana/pagina.js' type='module'></script></body>")
        self.assertEqual(review_assets.augment_review_html(existing), existing)
        upper = b'<!DOCTYPE HTML><HTML><BODY>test</BODY></HTML>'
        self.assertIn(SCRIPT + b'\n</BODY>', review_assets.augment_review_html(upper))
        unicode_lines = '<html>\n<body>ą — prima riga\rseconda riga\n</body></html>'.encode()
        self.assertEqual(review_assets.augment_review_html(unicode_lines),
                         unicode_lines.replace(b'</body>', b'\n' + SCRIPT + b'\n</body>'))
        for data in (b'{"html": "</body>"}', b'%PDF-1.7\n', b'plain text'):
            self.assertEqual(review_assets.augment_review_html(data), data)

    def test_build_augments_only_reviewable_copies_and_records_served_hashes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            destination = root / 'public'
            mounts = {name: root / 'preview' / name for name in review_assets.MOUNTS}
            sources = {
                'daiana/index.html': HTML,
                'daiana/sessione.html': HTML,
                'daiana/guida.html': HTML,
                'daiana/pagina.js': b'export {};\n',
                'daiana/manifest.json': b'{"version": "test", "backend": {}}\n',
                'revisione/index.html': HTML,
                'revisione/review.html': HTML,
                'revisione/lesson-source.json': b'{}\n',
                'corpus-revisione/index.html': HTML,
                'materiali-revisione/example.html': HTML,
                'materiali-revisione/example.pdf': b'%PDF-1.7\n',
                'materiali-revisione/c2-riprova-originale-20261206.html': HTML,
            }
            source_hash = hashlib.sha256(HTML).hexdigest()
            file_record = {'sha256': source_hash, 'bytes': len(HTML)}
            manifest = {
                'files': {'example.html': file_record, 'example.pdf': {'sha256': 'pdf-original'}},
                'entries': [{'path': 'example.html', **file_record,
                             'source': {'sha256': 'historical-library-original'}}],
            }
            sources['materiali-revisione/manifest.json'] = (json.dumps(manifest) + '\n').encode()
            for name, data in sources.items():
                mount, relative = name.split('/', 1)
                target = mounts[mount] / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            for name in ('index.html', 'multidiscipline/index.html', 'unrelated/index.html'):
                target = destination / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(HTML)
            with patch.object(review_assets, 'ROOT', root), patch.object(review_assets, 'MOUNTS', mounts), \
                    patch.object(review_assets, 'build_commit', return_value='a' * 40), \
                    patch.dict(os.environ, {'VERCEL_URL': ''}):
                review_assets.publish_review_assets(destination)
                # Rebuilding existing public output must not accumulate loaders.
                review_assets.publish_review_assets(destination)
                from tools.revision_preview import preview_handler
                handler_class = preview_handler()
                handler = handler_class.__new__(handler_class)
                handler.path = '/materiali-revisione/manifest.json'
                handler.wfile = io.BytesIO()
                handler.send_response = lambda status: self.assertEqual(status, 200)
                handler.send_header = lambda *args: None
                handler.end_headers = lambda: None
                with patch.dict(os.environ, {'ASTRA_LOG': '0'}):
                    handler.dispatch_officina(False)
                local_manifest = json.loads(handler.wfile.getvalue())
            for name in ('index.html', 'multidiscipline/index.html', 'revisione/index.html',
                         'revisione/review.html', 'corpus-revisione/index.html',
                         'materiali-revisione/example.html'):
                self.assertEqual((destination / name).read_bytes().count(SCRIPT), 1, name)
            for name in ('daiana/index.html', 'daiana/sessione.html', 'daiana/guida.html',
                         'unrelated/index.html'):
                self.assertEqual((destination / name).read_bytes(), HTML, name)
            self.assertEqual((destination / 'materiali-revisione/example.pdf').read_bytes(), b'%PDF-1.7\n')
            self.assertFalse((destination / 'revisione/lesson-source.json').exists())
            self.assertFalse((destination / 'materiali-revisione/c2-riprova-originale-20261206.html').exists())
            for name, data in sources.items():
                mount, relative = name.split('/', 1)
                self.assertEqual((mounts[mount] / relative).read_bytes(), data, name)
            generated = json.loads((destination / 'materiali-revisione/manifest.json').read_text())
            self.assertEqual(local_manifest, generated)
            served = (destination / 'materiali-revisione/example.html').read_bytes()
            for record in (generated['files']['example.html'], generated['entries'][0]):
                self.assertEqual(record['source_sha256'], source_hash)
                self.assertEqual(record['source_bytes'], len(HTML))
                self.assertEqual(record['sha256'], hashlib.sha256(served).hexdigest())
                self.assertEqual(record['served_sha256'], record['sha256'])
                self.assertEqual(record['bytes'], len(served))
                self.assertEqual(record['served_bytes'], len(served))
                self.assertEqual(record['transformation']['script'], '/daiana/pagina.js')
            self.assertEqual(generated['entries'][0]['source'], manifest['entries'][0]['source'])
            self.assertEqual(generated['files']['example.pdf'], manifest['files']['example.pdf'])
            public_receipt = json.loads((destination / 'daiana/manifest.json').read_text())
            api_receipt = json.loads((root / 'review-build.json').read_text())
            self.assertEqual(public_receipt['codeCommit'], api_receipt['codeCommit'])
            self.assertEqual(public_receipt['codeCommit'], 'a' * 40)

    def test_preview_response_keeps_security_headers_and_product_response_unchanged(self):
        from multidiscipline.web import Handler
        from tools.revision_preview import preview_handler

        preview = preview_handler()

        def response(handler_class, path, mime='text/html; charset=utf-8', status=200):
            handler = handler_class.__new__(handler_class)
            handler.path = path
            handler.wfile = io.BytesIO()
            headers = {}
            handler.send_response = lambda value: headers.update(status=value)
            handler.send_header = lambda name, value: headers.update({name: value})
            handler.end_headers = lambda: None
            with patch.dict(os.environ, {'ASTRA_LOG': '0'}):
                handler.response(HTML, status=status, mime=mime)
            return handler.wfile.getvalue(), headers

        product_body, product_headers = response(Handler, '/')
        self.assertEqual(product_body, HTML)
        for path in ('/', '/index.html', '/multidiscipline/index.html', '/revisione',
                     '/revisione/', '/revisione/review.html?cric_review=lesson',
                     '/corpus-revisione/index.html', '/materiali-revisione/example.html'):
            body, headers = response(preview, path)
            self.assertEqual(body.count(SCRIPT), 1, path)
            self.assertEqual(headers['Content-Length'], str(len(body)))
            for name in ('Content-Security-Policy', 'X-Content-Type-Options', 'Referrer-Policy', 'Cache-Control'):
                self.assertEqual(headers[name], product_headers[name], (path, name))
            self.assertIn("frame-ancestors 'none'", headers['Content-Security-Policy'])
        for path in ('/daiana/', '/daiana/index.html', '/daiana/sessione.html', '/daiana/guida.html',
                     '/api/example.html', '/materiali-revisione/example.pdf',
                     '//api',
                     '/revisione/../api/example.html', '/revisione/%2e%2e/api/example.html'):
            self.assertEqual(response(preview, path)[0], HTML, path)
        self.assertEqual(response(preview, '/revisione/review.html', status=403)[0], HTML)
        self.assertEqual(response(preview, '/revisione/review.html', mime='application/json')[0], HTML)


if __name__ == '__main__':
    unittest.main()
