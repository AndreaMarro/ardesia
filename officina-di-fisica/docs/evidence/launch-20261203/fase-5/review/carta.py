"""Controlla letture originali e annotate con PDFKit e Poppler sullo stesso A4 del banco."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

def get_text(file):
    return ' '.join(subprocess.check_output(['pdftotext','-layout',str(file),'-'],text=True).split())

def pixels(file, frame, page_height):
    x,y,width,height=frame
    cmd=['pdftoppm','-gray','-f','1','-l','1','-r','72','-x',str(int(x)),'-y',str(int(page_height-y-height)),'-W',str(int(width)),'-H',str(int(height)),str(file)]
    raw=subprocess.check_output(cmd); magic, dimensions, maxval, body = raw.split(b'\n',3)
    assert magic==b'P5' and maxval==b'255', (magic,dimensions,maxval)
    return body

args=argparse.ArgumentParser(description=__doc__);args.add_argument('directory',type=Path);args.add_argument('--swift-binary',type=Path);opts=args.parse_args()
root=opts.directory.resolve();replay=json.loads((root/'lezione-e-ricevuta.json').read_text());source=next(p for p in replay['profili'] if p['motore']=='chromium');report={'sha':replay['sha'],'tree':replay['tree'],'lettori':['PDFKit macOS','Poppler (pdftotext e pdftoppm)'],'carte':[]}
with tempfile.TemporaryDirectory(prefix='cric-f5-annota-') as scratch:
    binary=opts.swift_binary.resolve() if opts.swift_binary else Path(scratch)/'annota'
    if not opts.swift_binary:subprocess.run(['swiftc','-O',str(Path(__file__).with_name('annota.swift')),'-o',str(binary)],check=True)
    for key,tag in [('cartaTutor','Segno personale del tutor'),('cartaCondivisa','Motivo la scelta del volume')]:
        manifest=source[key];original=root/manifest['file'];marked=original.with_stem(original.stem+'-annotata');before=digest(original);assert before==manifest['sha256']
        native=json.loads(subprocess.check_output([str(binary),str(original),str(marked),tag],text=True));after=digest(original);assert before==after
        original_text=get_text(original);marked_text=get_text(marked)
        for qty in ['450 cm³','405 cm³','45 cm³','Tavola 2D','Appunti']:assert qty in original_text and qty in marked_text,qty
        public='Confronta le condizioni dei due blocchi e indica quale parte emerge.';assert (public in original_text)==(key=='cartaCondivisa')
        assert (public in marked_text)==(key=='cartaCondivisa');assert 'ritaglio viola' not in original_text+marked_text
        if key=='cartaCondivisa':assert 'Segno personale del tutor' not in marked_text
        changes={}
        for feature in ['notaPt','trattoPt']:
            before_pixels=pixels(original,native[feature],native['paginaPt'][3]);after_pixels=pixels(marked,native[feature],native['paginaPt'][3]);assert len(before_pixels)==len(after_pixels)
            delta=sum(old>=192 and new<128 for old,new in zip(before_pixels,after_pixels));assert delta>8,(feature,delta);changes[feature]=delta
        report['carte'].append({'originale':original.name,'copia':marked.name,'originaleSHA256':before,'originaleIntatto':after==before,'copiaSHA256':digest(marked),'pdfkit':native,
                                'poppler':{'quantitaSelezionabiliPrimaEDopo':True,'nuoviPixelScuri':changes,'istruzioneCondivisa':public in marked_text}})
(root/'carta.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print('PASS',report['sha'],[(c['originale'],c['poppler']['nuoviPixelScuri']) for c in report['carte']]);
