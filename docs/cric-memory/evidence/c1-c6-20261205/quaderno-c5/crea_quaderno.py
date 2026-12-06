from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from math import atan2, cos, sin
from xml.sax.saxutils import escape
base='/usr/share/fonts/truetype/dejavu/'
for name,file in [('Sans','DejaVuSans'),('Bold','DejaVuSans-Bold'),('Serif','DejaVuSerif'),('Display','DejaVuSerif-Bold')]:
 pdfmetrics.registerFont(TTFont(name,base+file+'.ttf'))
C=canvas.Canvas('CRIC-Quaderno-C5-ottica.pdf',pagesize=A4); C.setTitle('CRIC | Quaderno C5: Metti a fuoco'); C.setAuthor('Officina di Fisica · Andrea Marro')
W,H=A4; paper=HexColor('#FCF9F1'); ink=HexColor('#18243A'); teal=HexColor('#006B67'); brick=HexColor('#A63C20'); edge=HexColor('#D6DCD3'); pale=HexColor('#EAF3EE')
def txt(x,y,s,size=10,font='Sans',c=ink):
 C.setFillColor(c);C.setFont(font,size);C.drawString(x,y,s)
def para(s,x,y,w=495,size=10.6,leading=16,font='Serif'):
 p=Paragraph(s,ParagraphStyle('x',fontName=font,textColor=ink,fontSize=size,leading=leading)); _,h=p.wrap(w,1000);p.drawOn(C,x,y-h);return y-h
def line(x,y,x2,y2,c=edge,w=0.8,d=None):
 C.setStrokeColor(c);C.setLineWidth(w);C.setDash(d or []);C.line(x,y,x2,y2);C.setDash([])
def rect(x,y,w,h,fill):
 C.setFillColor(fill);C.rect(x,y,w,h,fill=1,stroke=0)
def arrow(x,y,x2,y2,c=ink,w=1.5):
 line(x,y,x2,y2,c,w); a=atan2(y2-y,x2-x)
 for d in (-.58,.58):line(x2,y2,x2-7*cos(a+d),y2-7*sin(a+d),c,w)
def link(x,y,label,dest,internal=False):
 txt(x,y,label,9,'Bold',teal); w=pdfmetrics.stringWidth(label,'Bold',9);line(x,y-2,x+w,y-2,teal,.6)
 if internal:C.linkRect('',dest,(x,y-4,x+w,y+11),relative=0,thickness=0)
 else:C.linkURL(dest,(x,y-4,x+w,y+11),relative=0,thickness=0)
def page(n,section):
 rect(0,0,W,H,paper);rect(0,H-8,W,8,teal)
 txt(48,790,'CRIC',25,'Bold');txt(132,802,'QUADERNI DI FISICA',10,'Bold',teal)
 txt(132,785,'OFFICINA DI FISICA  /  C5 · ONDE, OTTICA E RADIAZIONI',8.4,'Sans')
 line(48,768,547,768);line(48,53,547,53)
 txt(48,34,'ANDREA MARRO  /  CRIC',8,'Bold',teal);txt(212,34,'C5-L10 · CAMPIONE EDITORIALE · BOZZA 01',7.4)
 txt(500,34,f'{n} / 2',8,'Bold')
 txt(48,739,section,10,'Bold',teal)
def rays(x,y,w,h,p,q,label,small=False):
 # One horizontal scale per diagram, constant vertical scale; ray data are shared.
 rect(x,y,w,h,white); axis=y+h*.50; center=x+w*.58; sx=(w-82)/(p+q); sy=19 if not small else 12
 def X(z):return center+z*sx
 def Y(z):return axis+z*sy
 left=x+13;right=x+w-12
 line(left,axis,right,axis,ink,.65);line(center,Y(-2.05),center,Y(2.36),ink,1.05)
 arrow(X(-p),axis,X(-p),Y(2),ink,1.4)
 ih=-2*q/p
 arrow(X(q),axis,X(q),Y(ih),brick,1.45)
 line(X(-p),Y(2),center,Y(2),teal,1.5);line(center,Y(2),X(q),Y(ih),teal,1.5)
 line(X(-p),Y(2),X(q),Y(ih),ink,1.05,[3,2])
 for z,t in [(-10,'F'),(10,'F′')]:
  if left<X(z)<right:line(X(z),axis-3,X(z),axis+3,ink,.65);txt(X(z)-3,axis-12,t,7)
 txt(X(-p)-2,Y(2)+7,'A',8,'Bold');txt(X(q)+3,Y(ih)-4,'A′',8,'Bold',brick)
 txt(center-13,Y(2.36)+2,'lente',7,'Sans');txt(x+9,y+8,label,7.2,'Sans')
def compare():
 x,y,w,h=48,432,499,100;rect(x,y,w,h,white)
 axis=y+44; center=255; sx=7.6
 line(x+13,axis,x+w-12,axis,ink,.65);line(center,axis-30,center,axis+34,ink,1.2)
 for z,l in [(-10,'F'),(10,'F′')]:
  xx=center+z*sx;line(xx,axis-3,xx,axis+3,ink,.7);txt(xx-4,axis-13,l,7)
 ox=center-15*sx; oy=axis+24; qx=center+30*sx; qy=axis-48
 # Vertical scale adjusted to avoid border. m=-2 remains exact.
 oy=axis+15;qy=axis-30
 arrow(ox,axis,ox,oy,ink);arrow(qx,axis,qx,qy,brick)
 line(ox,oy,center,oy,teal,1.5);line(center,oy,qx,qy,teal,1.5);line(ox,oy,qx,qy,ink,1.05,[3,2])
 txt(ox-6,oy+6,'A',8,'Bold');txt(qx+4,qy,'A′',8,'Bold',brick);txt(center-14,axis+37,'lente',7)
 txt(60,443,'p = 15 cm     f = 10 cm     q = 30 cm',7.4,'Sans')
page(1,'01  /  PREVEDI E DISEGNA');C.bookmarkPage('inizio');C.addOutlineEntry('1. Previsione e svolgimento','inizio',0)
txt(48,694,'Metti a fuoco',39,'Display')
txt(48,658,'Dove va lo schermo quando sposti l’oggetto?',16,'Bold')
para('Una lente convergente e uno schermo mobile. L’obiettivo non è solo trovare un numero: è spiegare <b>dove</b> si forma l’immagine e <b>perché</b> lo schermo deve stare proprio lì.',48,631)
rect(48,514,499,66,pale);txt(63,561,'PRIMA DEL CONTO',9,'Bold',teal)
para('Distanza focale <b>f = 10 cm</b>; oggetto alto <b>2 cm</b>, a <b>p = 30 cm</b> dalla lente. Lo schermo va a 15 o a 30 cm? L’immagine è dritta o capovolta?',63,550,465,10.5,15)
rays(48,369,499,131,30,15,'A: punta dell’oggetto. A′: punta dell’immagine. Continuo: raggio parallelo in ingresso; tratteggio: raggio centrale.')
para('Nel disegno i due raggi partono dalla punta A. Quello parallelo all’asse attraversa il fuoco F′ dopo la lente. Quello centrale continua diritto. L’intersezione A′ è sotto l’asse, quindi l’immagine è capovolta.',48,354)
txt(48,288,'02  /  RISOLVI PASSO PER PASSO',10,'Bold',teal)
para('Per una lente sottile, <b>1/f = 1/p + 1/q</b>, dove q è positiva se l’immagine si forma dal lato opposto all’oggetto. Qui usiamo centimetri per tutte le distanze.',48,272)
txt(58,222,'1/q = 1/10 − 1/30 = 3/30 − 1/30 = 2/30 = 1/15 cm⁻¹',13,'Bold')
para('Invertendo ottieni <b>q = 15 cm</b>. L’ingrandimento vale m = −q/p = −15/30 = −1/2. Quindi h′ = m·h = −1 cm: il meno indica il verso capovolto, non una lunghezza negativa.',48,200)
link(48,124,'Continua: sposta l’oggetto e riprova','trasferimento',True)
link(48,97,'Apri Officina di Fisica · catalogo ufficiale','https://officina-di-fisica.vercel.app/')
C.showPage()
page(2,'03  /  VERIFICA E TRASFERISCI');C.bookmarkPage('trasferimento');C.addOutlineEntry('2. Verifica e trasferimento','trasferimento',0)
txt(48,696,'Cambio distanza.',33,'Display')
txt(48,657,'La direzione dello schermo non è intuitiva.',15,'Bold')
rect(48,554,499,73,pale);txt(63,608,'FERMATI QUI E PREVEDI',9,'Bold',teal)
para('Ora avvicina l’oggetto alla lente: p = 15 cm. Lo schermo deve andare a destra, più lontano dalla lente, o tornare verso la lente? Motiva la risposta in una frase.',63,594,465,10.5,15)
compare()
para('I raggi escono meno convergenti: occorre più spazio prima che si incrocino. Nel disegno la punta dell’immagine è più in basso e più lontana di prima.',48,412)
txt(48,362,'04  /  CONFRONTA LA TUA PREVISIONE',10,'Bold',teal)
txt(57,330,'1/q = 1/10 − 1/15 = 3/30 − 2/30 = 1/30 cm⁻¹',13,'Bold')
para('L’immagine è a <b>30 cm</b>: sposti lo schermo da 15 a 30 cm. Il rapporto m = −30/15 = −2, quindi h′ = −4 cm. Non confondere il movimento dell’oggetto con quello dell’immagine.',48,306)
txt(48,247,'PROVA LIMITE',9,'Bold',brick)
para('Metti l’oggetto esattamente sul fuoco, p = f. Allora 1/q = 0: i raggi partiti dallo stesso punto emergono paralleli e nessuno schermo a distanza finita mette a fuoco quel punto.',48,235)
txt(48,174,'RIFAI L’ESPERIMENTO',9,'Bold',teal)
link(48,151,'Simulazione esterna · Ottica geometrica, PhET','https://phet.colorado.edu/it/simulations/geometric-optics')
link(48,127,'Approfondimento · Lenti sottili, OpenStax (inglese)','https://openstax.org/books/university-physics-volume-3/pages/2-4-thin-lenses')
link(48,100,'Torna alla prima previsione','inizio',True)
C.save()
