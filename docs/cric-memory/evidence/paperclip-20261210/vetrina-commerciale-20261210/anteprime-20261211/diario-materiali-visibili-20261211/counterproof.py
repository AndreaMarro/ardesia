"""Reject boundary mutations even when an attacker supplies matching new hashes."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
from build import hashes
from verify import verify


def check(site):
    cases = [
        ('unexpected_pdf', 'extra.pdf', None, b'invented fixture', 'Unexpected public file'),
        ('unapproved_crop', 'assets/onde-pianta.webp', None, b'invented fixture', 'scene crops'),
        ('private_route', 'index.html', 'href="#strumenti"', 'href="https://quaderni-ardesia-cric.vercel.app/studente.html"', 'External origin'),
        ('second_script', 'index.html', '</body>', '<script src="/other.js"></script></body>', 'Script inventory'),
        ('remote_voice', 'assets/vetrina.js', 'voice.localService === true', 'true', 'local-only voice'),
        ('private_resource', 'index.html', 'id="onde-3d"', 'id="onde-3d" src="/corsi/manuale.pdf"', 'Missing or out-of-scope target'),
        ('changed_renderer', 'assets/quaderno-esempio.js', "independent:'Senza aiuti registrati'", "independent:'Acquisito'", 'Original renderer'),
        ('changed_font', 'assets/baskervville0.woff2', None, b'invented fixture', 'italic font'),
        ('private_import', 'assets/vetrina.js', "import {mountBook, sample}", "import '/api/private.js';\nimport {mountBook, sample}", 'Unexpected JS import'),
        ('external_css', 'assets/offerta.css', '@font-face', '@import url(https://example.invalid/style.css);\n@font-face', 'Unexpected CSS import'),
        ('hidden_primary_example', 'index.html', 'id="onde-3d"', 'id="onde-3d" hidden', 'visible article'),
        ('truncated_diary', 'assets/vetrina.js', '  mountBook(notebook', '  examples.splice(1);\n  mountBook(notebook', 'Approved demo adapter differs'),
    ]
    results = []
    for name, file, old, new, reason in cases:
        with tempfile.TemporaryDirectory() as temp:
            copy = Path(temp) / 'site'
            shutil.copytree(site, copy)
            path = copy / file
            if old:
                text = path.read_text()
                assert old in text, name
                path.write_text(text.replace(old, new, 1))
            else:
                path.write_bytes(new)
            try:
                verify(copy, hashes(copy))
            except ValueError as exc:
                assert reason in str(exc), (name, str(exc))
                results.append({'case': name, 'rejected': str(exc)})
            else:
                raise AssertionError(name)
    return results


if __name__ == '__main__':
    print(json.dumps(check(Path(sys.argv[1]).resolve()), indent=2))
