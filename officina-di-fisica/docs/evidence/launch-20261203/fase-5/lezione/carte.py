"""Read the original and the annotated PDFs with PDFKit and independent Poppler GLib.

Usage on macOS with Swift, Poppler and its GLib binding: python3 carte.py EVIDENCE
"""
import argparse
import ctypes as C
from ctypes.util import find_library
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import tempfile


class Rect(C.Structure):
    _fields_ = [(name, C.c_double) for name in ('x1', 'y1', 'x2', 'y2')]


class Mapping(C.Structure):
    _fields_ = [('area', Rect), ('annot', C.c_void_p)]


class List(C.Structure):
    pass


List._fields_ = [('data', C.POINTER(Mapping)), ('next', C.POINTER(List)), ('previous', C.POINTER(List))]


def bind(lib, name, returns, *arguments):
    fn = getattr(lib, name)
    fn.argtypes = arguments
    fn.restype = returns
    return fn


class Poppler:
    def __init__(self):
        p = C.CDLL(find_library('poppler-glib'))
        glib = C.CDLL(find_library('glib-2.0'))
        gobject = C.CDLL(find_library('gobject-2.0'))
        self.version = bind(p, 'poppler_get_version', C.c_char_p)().decode()
        self.open_file = bind(p, 'poppler_document_new_from_file', C.c_void_p, C.c_char_p, C.c_char_p, C.c_void_p)
        self.pages = bind(p, 'poppler_document_get_n_pages', C.c_int, C.c_void_p)
        self.page = bind(p, 'poppler_document_get_page', C.c_void_p, C.c_void_p, C.c_int)
        self.text = bind(p, 'poppler_page_get_text', C.c_void_p, C.c_void_p)
        self.annots = bind(p, 'poppler_page_get_annot_mapping', C.POINTER(List), C.c_void_p)
        self.kind = bind(p, 'poppler_annot_get_annot_type', C.c_int, C.c_void_p)
        self.contents = bind(p, 'poppler_annot_get_contents', C.c_void_p, C.c_void_p)
        self.rect = bind(p, 'poppler_annot_get_rectangle', None, C.c_void_p, C.POINTER(Rect))
        self.free_list = bind(p, 'poppler_page_free_annot_mapping', None, C.POINTER(List))
        self.free = bind(glib, 'g_free', None, C.c_void_p)
        self.unref = bind(gobject, 'g_object_unref', None, C.c_void_p)

    def string(self, ptr):
        if not ptr:
            return ''
        result = C.string_at(ptr).decode()
        self.free(ptr)
        return result

    def read(self, file, quantities):
        document = self.open_file(file.as_uri().encode(), None, None)
        assert document, file
        texts, annotations = [], []
        for i in range(self.pages(document)):
            page = self.page(document, i)
            texts.append(self.string(self.text(page)))
            first = self.annots(page)
            node = first
            while node:
                annot = node.contents.data.contents.annot
                kind = self.kind(annot)
                if kind in (3, 15):  # Public PopplerAnnotType values FreeText and Ink.
                    rect = Rect()
                    self.rect(annot, C.byref(rect))
                    annotations.append({'type': 'FreeText' if kind == 3 else 'Ink', 'contents': self.string(self.contents(annot)),
                                        'boxPt': [rect.x1, rect.y1, rect.x2 - rect.x1, rect.y2 - rect.y1], 'page': i + 1})
                node = node.contents.next
            if first:
                self.free_list(first)
            self.unref(page)
        pages = self.pages(document)
        self.unref(document)
        content = ' '.join(texts)
        compact = ''.join(content.split()).replace('\u200b', '')
        by_value = {value: ''.join(value.split()) in compact for value in quantities}
        return {'pages': pages, 'quantities': by_value, 'markup': annotations,
                'instruction': 'Confronta i due casi in acqua.' in content,
                'privateTutorNotebook': 'taccuino-riservato' in content}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    root = parser.parse_args().directory.resolve()
    proofs = {}
    poppler = Poppler()
    with tempfile.TemporaryDirectory(prefix='cric-pdfkit-case-') as tmp:
        executable = Path(tmp) / 'annota'
        subprocess.run(['swiftc', str(Path(__file__).with_name('annota-caso.swift')), '-o', str(executable)], check=True)
        for name, density, immersed, emerged in [('E007-v1', 800, '360', '90'), ('Caso-800', 800, '360 cm³', '90 cm³'), ('Caso-900', 900, '405 cm³', '45 cm³')]:
            original, annotated = [root / f'{name}-{part}.pdf' for part in ('originale', 'annotato')]
            receipt = root / f'{name}-pdfkit.json'
            initial_hash = sha256(original.read_bytes()).hexdigest()
            subprocess.run([str(executable), str(original), str(annotated), str(receipt)], check=True)
            native = json.loads(receipt.read_text())
            values = ['450 cm³', str(density)+' kg/m³', '1000 kg/m³', immersed, emerged]
            before, after = poppler.read(original, values), poppler.read(annotated, values)
            marks = {entry['type']: entry for entry in after['markup']}
            assert set(marks) == {'FreeText', 'Ink'}, marks
            assert marks['FreeText']['contents'] == native['testoNota'] and marks['Ink']['contents'] == native['testoTratto']
            max_error = max(abs(a - b) for kind, coords in [('FreeText', 'coordinateNota'), ('Ink', 'coordinateTratto')]
                            for a, b in zip(marks[kind]['boxPt'], native[coords], strict=True))
            assert max_error < .02, (name, max_error, marks, native)
            assert before['markup'] == [] and native['areaAppuntiTrovata'] and native['trattiRiletti'] == 1
            assert all(all(version['quantities'].values()) and version['pages'] == 1 and not version['privateTutorNotebook']
                       and version['instruction'] == (name != 'E007-v1') for version in [before, after])
            assert sha256(original.read_bytes()).hexdigest() == initial_hash
            subprocess.run(['pdftoppm', '-gray', '-png', '-scale-to', '960', '-f', '1', '-l', '1', '-singlefile',
                            str(annotated), str(root / f'{name}-annotato-bn')], check=True)
            proofs[name] = {'status': 'PASS', 'source': original.name, 'originalSHA256': initial_hash, 'annotated': annotated.name,
                            'annotatedSHA256': sha256(annotated.read_bytes()).hexdigest(), 'pdfkit': receipt.name,
                            'popplerVersion': poppler.version, 'beforePoppler': before, 'afterPoppler': after,
                            'coordinateDifferencePtBetweenReaders': max_error}
    (root / 'carte.json').write_text(json.dumps(proofs, ensure_ascii=False, indent=2)+'\n')
    print('Tre A4 originali e tre copie annotate verificate con PDFKit e Poppler ' + poppler.version)


if __name__ == '__main__':
    main()
