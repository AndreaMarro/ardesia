"""Verify native annotations and selectable quantities from two independent PDF readers on macOS."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def quantity_checks(file, tokens):
    text = subprocess.check_output(['pdftotext', '-layout', str(file), '-'], text=True)
    compact = ''.join(text.split()).replace('\u200b', '')
    return {token: ''.join(token.split()) in compact for token in tokens}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='Uscita di viste.mjs')
    parser.add_argument('--base', action='store_true', help='Registra anche la perdita di testo nella base F3')
    args = parser.parse_args()
    root = args.directory.resolve()
    cases = {
        'E007': ('E007-A4.pdf', ['450 cm³', '800 kg/m³', '1000 kg/m³', '360', '90']),
        'Campo': ('Campo-tabella-A4.pdf', ['Tempo (s)', 'Posizione (m)', 'Distanza (m)', '4+1212', '11−226']),
    }
    answers = {}
    with tempfile.TemporaryDirectory(prefix='cric-f4-pdfkit-') as scratch:
        executable = str(Path(scratch) / 'annota')
        subprocess.run(['swiftc', str(Path(__file__).with_name('annota.swift')), '-o', executable], check=True)
        for name, (original, quantities) in cases.items():
            source, annotated = root / original, root / f'{name}-annotato.pdf'
            receipt = root / f'{name}-annotazione.json'
            initial_hash = digest(source)
            result = subprocess.run([executable, str(source), str(annotated), str(receipt)], capture_output=True, text=True)
            native = json.loads(receipt.read_text())
            original_text = quantity_checks(source, quantities)
            final_text = quantity_checks(annotated, quantities)
            gray = root / f'{name}-foglio-annotato-bn'
            subprocess.run(['pdftoppm', '-gray', '-png', '-scale-to', '960', '-f', '1', '-l', '1', '-singlefile',
                            str(annotated), str(gray)], check=True)
            valid = (result.returncode == 0 and native['areaAppuntiTrovata'] and native['pagine'] == 1
                     and all(original_text.values()) and all(final_text.values()) and digest(source) == initial_hash)
            answers[name] = dict(originale=original, sha256Originale=initial_hash, annotato=annotated.name,
                                 sha256Annotato=digest(annotated), primaPoppler=original_text, dopoPoppler=final_text,
                                 pdfkit=receipt.name, exitPDFKit=result.returncode, stderrPDFKit=result.stderr.strip(),
                                 stampaBN=gray.with_suffix('.png').name, esito='PASS' if valid else 'DIFETTO OSSERVATO')
    (root / 'carte.json').write_text(json.dumps(answers, ensure_ascii=False, indent=2) + '\n')
    if not args.base and any(row['esito'] != 'PASS' for row in answers.values()):
        raise SystemExit('Verificare carte.json. Una delle due letture ha perso dati o annotazioni.')
    print(' / '.join(f"{name} {row['esito']}" for name, row in answers.items()))


if __name__ == '__main__':
    main()
