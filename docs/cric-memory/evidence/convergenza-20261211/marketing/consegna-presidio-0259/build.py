from pathlib import Path
import hashlib, subprocess, json, datetime, re, io
from zoneinfo import ZoneInfo
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.barcode.qr import QrCodeWidget

D=Path(__file__).parent
repo=D.parents[1]/'memory'
origin='https://cric.studio/'
rev='f8a475d8d6817bb07bff50072421488d0378b1e8'
base='docs/cric-memory/evidence/paperclip-20261210/vetrina-commerciale-20261210/anteprime-20261211/offerta-20261211/site/'
def gitblob(path):return subprocess.check_output(['git','-C',str(repo),'show',rev+':'+path])
def sha(b):return hashlib.sha256(b).hexdigest()
cover=gitblob(base.replace('offerta-20261211/site/','rimandi-libro-20261211/overlay/')+'assets/estratto-2.png')
live=subprocess.check_output(['/usr/bin/curl','-fsS','--max-time','20',origin+'assets/estratto-2.png'])
assert sha(cover)==sha(live),'cover not identical to released source'
img=Image.open(io.BytesIO(cover)).convert('RGB')
colors={'ink':'#172838','navy':'#102d57','blue':'#1749ae','paper':'#f8f6ee','sun':'#f6d54b','muted':'#4b606c','line':'#c5c9c4'}
fontdir=Path('/System/Library/Fonts/Supplemental')
for name,file in [('Serif','Georgia.ttf'),('Sans','Arial.ttf'),('Bold','Arial Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,str(fontdir/file)))
q=QrCodeWidget(origin); q.qr.make(); matrix=q.qr.modules
courses=['Strumenti e meccanica','Fluidi','Termodinamica','Elettricità e magnetismo','Onde, ottica e radiazioni']
def make(path,W,H,compact=False):
 c=canvas.Canvas(str(path),pagesize=(W,H))
 c.setTitle('CRIC · Fisica per il semestre filtro di Medicina');c.setAuthor('Ardesia–CRIC')
 m=34 if compact else 42
 def txt(s,x,y,size,font='Sans',col='ink',right=False):
  c.setFillColor(HexColor(colors[col]));c.setFont(font,size)
  assert pdfmetrics.stringWidth(s,font,size) <= W-2*m+0.1, s
  (c.drawRightString if right else c.drawString)(x,y,s)
 def rect(x,y,w,h,col):
  c.setFillColor(HexColor(colors[col]));c.rect(x,y,w,h,stroke=0,fill=1)
 def line(y):
  c.setStrokeColor(HexColor(colors['line']));c.setLineWidth(.7);c.line(m,y,W-m,y)
 rect(0,0,W,H,'paper')
 rect(0,H-8,W,8,'navy')
 top=H-m
 txt('ARDESIA / CRIC',m,top-5,12,'Bold','navy')
 txt('Andrea Marro',W-m,top-5,11,'Sans','muted',True)
 line(top-18)
 y=top-53
 size=31 if compact else 39
 txt('Fisica per',m,y,size,'Serif','navy')
 txt('Medicina',m,y-size-4,size,'Serif','navy')
 txt('Semestre filtro',m,y-2*size-21,16,'Bold','blue')
 txt('Sei microcorsi online in diretta.',m,y-2*size-47,12 if compact else 14,'Sans')
 txt('Materiali didattici inclusi.',m,y-2*size-64,12 if compact else 14,'Sans')
 cw=124 if compact else 155
 ch=cw*img.height/img.width
 cx=W-m-cw
 cy=top-35-ch
 c.drawImage(ImageReader(img),cx,cy,width=cw,height=ch)
 c.setStrokeColor(HexColor(colors['line']));c.setLineWidth(.6);c.rect(cx,cy,cw,ch,stroke=1,fill=0)
 txt('Pagina 73 · Estratto del manuale',cx,cy-12,8,'Sans','muted')
 # price block below hero (actual cover proportion retained)
 txt('Dai dati alla scelta della legge,',m,y-2*size-88,11 if compact else 13,'Sans','muted')
 txt('fino al controllo del risultato.',m,y-2*size-104,11 if compact else 13,'Sans','muted')
 yy=min(cy-32,y-2*size-121)
 rect(m,yy-5,W-2*m,2,'navy')
 txt('Scegli il microcorso',m,yy-28,19 if compact else 22,'Serif','navy')
 txt('39 € ciascuno',W-m,yy-28,20 if compact else 23,'Bold','blue',True)
 txt('C1–C5  ·  4 incontri da 90 min (6 ore)',m,yy-48,11 if compact else 12,'Bold','muted')
 row=18 if compact else 23
 for i,name in enumerate(courses):
  ry=yy-72-i*row
  txt(f'C{i+1:02d}'.replace('C0','C'),m,ry,10,'Bold','muted')
  txt(name,m+32,ry,13 if compact else 14,'Sans')
 y6=yy-72-5*row-5
 line(y6+9)
 txt('C6  Ripasso completo',m,y6-14,16 if compact else 18,'Bold','navy')
 txt('55 €',W-m,y6-14,20 if compact else 23,'Bold','blue',True)
 txt('6 incontri da 90 min (9 ore)',m,y6-33,11 if compact else 12,'Sans','muted')
 # footer – QR on white quiet zone
 foot=34 if compact else 45
 qsize=84 if compact else 100
 qx=W-m-qsize
 assert y6-45 >= foot+qsize+8,(H,y6,foot,qsize)
 rect(0,0,W,foot+qsize+18,'navy')
 c.setFillColor(white);c.rect(qx,foot,qsize,qsize,stroke=0,fill=1)
 n=len(matrix);cell=qsize/(n+8)
 c.setFillColor(black)
 for r,rowdata in enumerate(matrix):
  for col,v in enumerate(rowdata):
   if v:c.rect(qx+(col+4)*cell,foot+(n-1-r+4)*cell,cell,cell,stroke=0,fill=1)
 c.setFillColor(HexColor(colors['sun']));c.setFont('Bold',24 if compact else 29);c.drawString(m,foot+qsize-23,'cric.studio')
 c.setFillColor(white);c.setFont('Sans',12 if compact else 14)
 c.drawString(m,foot+qsize-46,'Sfoglia il libro. Prova gli esercizi.')
 c.drawString(m,foot+qsize-65,'Chiedi le prossime date.')
 c.setFont('Sans',9);c.drawString(m,foot+4,'Prezzi per l’intero microcorso.')
 c.linkURL(origin,(m,foot,qx-8,foot+qsize),relative=0)
 c.showPage();c.save()
 return {'page_pt':[W,H],'qr_bbox_pt':[qx,foot,qsize,qsize]}
a=make(D/'CRIC-locandina-A4.pdf',595.2756,841.8898)
b=make(D/'social-source.pdf',540,675,True)
def render(pdf,out,dpi):
 subprocess.run(['/opt/homebrew/bin/pdftoppm','-f','1','-l','1','-singlefile','-r',str(dpi),'-png',str(pdf),str(out)],check=True)
render(D/'CRIC-locandina-A4.pdf',D/'CRIC-locandina-A4',150)
render(D/'social-source.pdf',D/'CRIC-social-4x5',144)
for name,meta in [('CRIC-locandina-A4',a),('CRIC-social-4x5',b)]:
 im=Image.open(D/(name+'.png'));W,H=meta['page_pt'];x,y,w,h=meta['qr_bbox_pt'];sx=im.width/W;sy=im.height/H
 crop=im.crop((round(x*sx),round((H-y-h)*sy),round((x+w)*sx),round((H-y)*sy))).convert('1')
 crop.save(D/(name+'-qr-check.png'));meta['render_px']=list(im.size)
(D/'social-source.pdf').unlink()
(D/'copy.md').write_text('''# AND-278 · Testi pronti per verifica, nessun invio

## Studenti
Conosci le formule, ma ti blocchi quando devi impostare un esercizio di Fisica? Nei microcorsi CRIC lavoriamo sui passaggi: dai dati alla scelta della legge, dai calcoli al controllo del risultato.

Per il semestre filtro di Medicina, sei microcorsi online in diretta con Andrea Marro. C1–C5: 39 € ciascuno, quattro incontri da 90 minuti. C6 Ripasso completo: 55 €, sei incontri da 90 minuti. Materiali inclusi.

Prima di scegliere, sfoglia le pagine del libro e prova un esercizio su https://cric.studio/. Da lì puoi chiedere le prossime date del corso che ti interessa.

## Famiglie
Prima di scegliere un supporto per Fisica, guardate insieme un esempio di spiegazione. Su https://cric.studio/ trovate i programmi dei sei microcorsi per il semestre filtro di Medicina, i prezzi, le prove e alcune pagine autentiche del manuale.

I corsi si svolgono online in diretta: 39 € per ciascun C1–C5 (6 ore), 55 € per il ripasso C6 (9 ore), materiali inclusi. Le prossime date sono da concordare. La scelta resta dello studente.

## Testo breve per Telegram / didascalia
Fisica per il semestre filtro di Medicina: sei microcorsi online in diretta con Andrea Marro. C1–C5 39 € ciascuno (6 ore), C6 Ripasso completo 55 € (9 ore). Materiali inclusi. Sfoglia il libro e prova gli esercizi su https://cric.studio/. Chiedi le prossime date.

Nessuna disponibilità, promessa di voto o iscrizione confermata; nessun invio commerciale eseguito.
''')
receipt={'observed_at':datetime.datetime.now(ZoneInfo('Europe/Rome')).isoformat(timespec='seconds'),'owner':'presidio AND-278, proposta da verificare dal coordinatore','status':'ARTIFACTS_PRODUCED_QR_DECODE_PENDING','release_source':rev,'page_asset':'assets/estratto-2.png','page_sha256':sha(cover),'page_live_match':True,'public_destination':origin,'palette':colors,'print_font_substitutions':['Georgia','Arial'],'print':a,'social':b,'artifacts':{p.name:sha(p.read_bytes()) for p in D.glob('*') if p.is_file()},'new_model_calls':0,'external_messages_sent':0,'limits':['no human aesthetic acceptance','chosen page avoids the visual discrepancy between the archived cover (anthropomorphic wrench) and the non-anthropomorphic brief; no cover modification or product deployment','QR physical-device test not yet performed','no changes to repo, product, or native ticket status']}
(D/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(receipt,ensure_ascii=False))
