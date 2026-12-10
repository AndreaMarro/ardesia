#!/usr/bin/env python3
"""Produce six offline CRIC draft cards from the AND-7/11 review. Standard library only."""
import json
import sys
from pathlib import Path
from html import escape

# Centers and labels are in the same coordinate system. SVGs have no external references.
def draw(i, desc, lines, labels, extra=''):
    r = ['<svg viewBox="0 0 520 153" role="img" aria-labelledby="f%d" xmlns="http://www.w3.org/2000/svg">' % i,
         '<title id="f%d">%s</title>' % (i, escape(desc)),
         f'<defs><marker id="a{i}" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#1548a2"/></marker></defs>',extra]
    for t, points in lines:
        color={'b':'#1548a2','a':'#1548a2','r':'#b2381e','k':'#18323b','d':'#536971'}[t]
        opt=f' marker-end="url(#a{i})"' if t=='a' else ' stroke-dasharray="5 4"' if t=='d' else ''
        r.append(f'<path d="{points}" fill="none" stroke="{color}" stroke-width="{3 if t in "ra" else 1.6}"{opt}/>')
    for x,y,s in labels:
        r.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="17" font-family="Arial,sans-serif" fill="#152f39">{escape(s)}</text>')
    return ''.join(r)+'</svg>'

def fig(i):
    if i==1:
        return draw(i,'Stessi punti A e B su due assi. Le coordinate passano da 7 e 11 a 2 e 6 metri. La separazione resta di 4 metri.',
          [('d','M300 31V118M440 31V118M230 39V112'),('k','M55 39H482M55 112H482M55 33V45M230 106V118'),
           ('a','M300 39H440'),('a','M300 112H440'),('r','M300 33V45M300 106V118')],
          [(55,26,'0'),(230,26,'5'),(300,26,'A · 7'),(440,26,'B · 11'),(493,58,'x (m)'),(370,83,'4 m'),
           (230,138,'0'),(300,138,'A · 2'),(440,138,'B · 6'),(490,101,'x′ (m)'),(140,80,'origine +5 m →')])
    if i==2:
        return draw(i,'Il liquido entra da sinistra. Le due portate uscenti si sommano e restituiscono la portata in ingresso.',
          [('a','M45 77H197'),('a','M231 76L334 29H477'),('a','M231 78L334 126H477')],
          [(113,60,'36 mL/s'),(405,65,'840 mL/min'),(405,110,'Q₂ = ?'),(170,111,'raccordo')],
          '<path d="M28 77H232L334 29H490M232 77L334 126H490" fill="none" stroke="#d6e6ed" stroke-linejoin="round" stroke-width="25"/>')
    if i==3:
        return draw(i,'Ciclo orario A, B, C. Si espande lungo il lato obliquo e si comprime lungo la base alla pressione più bassa.',
          [('k','M80 7V127H492'),('b','M135 105L416 22V105Z'),('a','M207 83.73L292 58.63'),
           ('a','M416 42V83'),('a','M323 105H238'),('d','M106 22H416M106 105H135M135 105V128M416 105V128')],
          [(94,16,'p'),(488,147,'V'),(124,98,'A'),(433,24,'B'),(433,109,'C'),(41,71,'60 kPa'),(277,146,'4 L')],
          '<path d="M135 105L416 22V105Z" fill="#d7e5fa"/>')
    if i==4:
        return draw(i,'Nello stesso punto il campo è diretto a destra. La forza è parallela al campo per la carica positiva e opposta per quella negativa.',
          [('d','M300 16V140'),('a','M300 27H450'),('a','M300 78H418'),('a','M300 127H182'),
           ('r','M300 71V85M300 120V134')],
          [(110,32,'Campo E'),(104,83,'Forza su +q'),(104,132,'Forza su −q'),(317,62,'+q'),(317,116,'−q')])
    if i==5:
        return draw(i,'Oggetto a due focali a sinistra della lente. Il raggio che passa per il centro e quello deviato verso il fuoco si incontrano a due focali a destra, sotto l’asse.',
          [('k','M25 76H495M170 71V81M350 71V81'),('d','M260 8V145'),
           ('a','M80 76V29'),('a','M440 76V123'),('r','M80 29H260L440 123'),('b','M80 29L440 123')],
          [(80,18,'oggetto'),(79,98,'2f'),(170,99,'F'),(350,62,'F′'),(439,64,'2f'),(440,144,'immagine'),(260,148,'lente')],
          '<path d="M260 7Q239 70 260 128Q281 70 260 7Z" stroke="#40616a" fill="#d5e8f1"/>')
    return draw(i,'Passaggio singolo di un segnale acustico da A a B, a 30 centimetri di distanza. Il tempo è misurato fra due passaggi.',
      [('a','M95 78H425'),('k','M84 48V100M436 48V100'),('d','M84 112H436M84 106V118M436 106V118')],
      [(84,32,'A · avvio'),(436,32,'B · arresto'),(260,60,'1500 m/s'),(260,138,'30 cm')],
      '<rect x="81" y="43" width="358" height="56" rx="5" fill="#d8eaf3"/>')

# Quoted prompts and options, original editions C1–C6. Teaching text is draft.
cards=[
('Meccanica','Spostare l’origine','Q025','L003',1,
'Sposto l’origine di 5 m verso destra mantenendo verso e unità dell’asse. Quale quantità di uno stesso moto cambia?',
['Lo spostamento fra due istanti','La velocità media','La durata del moto','La posizione a ogni istante'],
'Quale grandezza dipende dal punto in cui hai scritto zero?',
'Si sposta il riferimento. I punti A e B restano dove sono.',
'Immagina che il corpo passi da A a B. Se la nuova origine è 5 m più a destra, la distanza orientata di ogni punto dalla nuova origine si ottiene sottraendo 5 m. Quindi x′ = x − 5 m.',
'Prima  11 − 7 = 4 m   ·   Dopo  6 − 2 = 4 m',
'Le due sottrazioni di 5 m si cancellano nella differenza. Anche la durata resta la stessa, quindi il rapporto fra spostamento e durata, cioè la velocità media, rimane invariato.',
'La posizione a ogni istante','Sottrarre 5 m allo spostamento. Prova a traslare entrambi gli estremi e a rifare la differenza.',
'Parti da x = 4 m e sposta l’origine di 3 m verso sinistra. Qual è la nuova coordinata?',
'La nuova origine vale −3 m nel vecchio asse. Da qui x′ = 4 − (−3) = 7 m.'),
('Fluidi','La portata che manca','Q044','L005',1,
'Da un raccordo escono due rami. In ingresso transitano 36 mL/s, nel primo ramo si misurano 840 mL/min. Quanto scorre in mL/s nel secondo ramo, in stato stazionario?',[],
'Quanti millilitri attraversano il primo ramo in un secondo?',
'Lo schema indica i versi. Le larghezze dei rami sono illustrative.',
'Consideriamo un liquido incomprimibile senza perdite né accumulo. In un secondo il volume che arriva deve uscire dai due rami. Il primo dato è già riferito al secondo. Per il ramo superiore dividiamo gli 840 mL di un minuto per 60 s.',
'Q₁ = 840/60 = 84/6 = 14 mL/s',
'Poiché Q in ingresso = Q₁ + Q₂, basta togliere dai 36 mL che entrano ogni secondo i 14 mL che escono dal primo ramo. Restano 36 − 14 = 22. Il controllo è 14 + 22 = 36.',
'22 mL/s','Sottrarre 840 da 36 mescola due intervalli di tempo. Un minuto contiene 60 secondi.',
'Entrano 1200 mL/min. Dal primo ramo escono 8 mL/s. Quanto esce dal secondo?',
'In un secondo entrano 1200/60 = 20 mL. Il ramo restante porta 20 − 8 = 12 mL/s.'),
('Termodinamica','L’area e il segno del lavoro','Q071','L08',1,
'Un ciclo quasi statico orario forma un triangolo nel piano p–V con base 4 L e altezza 60 kPa. Qual è il lavoro netto in J?',[],
'A parità di volume, qual è la pressione maggiore lungo il ciclo?',
'Da A a B il gas si espande. Da B a C il volume è costante. Da C ad A il gas si comprime.',
'Assumiamo positivo il lavoro compiuto dal gas. Per una piccola variazione di volume il lavoro vale circa p ΔV. Sul tratto di andata l’area sotto la curva conta positivamente, al ritorno negativamente. La differenza è l’area racchiusa.',
'W = 4 L × 60 kPa / 2 = 120 kPa·L',
'Nel ciclo orario, con V orizzontale e p verticale, l’espansione avviene a pressione maggiore della compressione. Il lavoro è positivo. Inoltre 1 kPa·L = 10³ Pa × 10⁻³ m³ = 1 Pa·m³ = 1 N·m = 1 J.',
'+120 J','Usare l’area del rettangolo raddoppia il risultato. Il triangolo ne occupa metà.',
'Il ciclo è antiorario, con base 2 L e altezza 30 kPa. Quanto lavoro compie il gas?',
'La compressione avviene a pressione maggiore. Si ottiene W = −2 × 30 / 2 = −30 J.'),
('Elettricità e magnetismo','Che cosa cambia con il segno?','Q011','L02',2,
'Sostituisci una piccola carica di prova +q con −q nello stesso punto, senza alterare le sorgenti. Quale cambiamento si osserva?',
['Si invertono sia campo sia forza','Il campo si annulla','La forza resta uguale e cambia solo la massa','La forza si inverte e il campo resta uguale'],
'Che cosa stabilisce il verso del campo in quel punto?',
'Le due righe rappresentano prove successive. Confronta la lunghezza delle due frecce di forza.',
'Il campo esterno E dipende dalle sorgenti, che restano ferme e inalterate. Supponiamo E diverso da zero. La forza elettrica sulla carica di prova vale F = q E. Scegliamo il verso positivo lungo il campo.',
'F(+q) = +q E   ·   F(−q) = −q E',
'Per esempio, con E = 3 N/C e una carica di +2 nC si hanno +6 nN lungo l’asse scelto. Con −2 nC si ottengono −6 nN. Il modulo resta 6 nN e il verso si inverte. Se il campo fosse nullo, entrambe le forze sarebbero nulle.',
'La forza si inverte e il campo resta uguale','Cambiare il segno delle sorgenti insieme a quello della carica di prova altererebbe il problema.',
'Che cosa accade se la carica di prova passa da +q a −2q?',
'F′ = (−2q) E = −2 F. La forza raddoppia in modulo e si inverte. Il campo esterno resta invariato.'),
('Onde e ottica','Dove va lo schermo?','Q091','L10',1,
'Una lente convergente sottile ha f = 8 cm. Un oggetto reale è a 16 cm. Calcola la distanza dell’immagine sul lato d’uscita in cm.',[],
'Quanto vale la distanza oggetto in unità di focale?',
'Il raggio parallelo all’asse passa poi per F′. Il raggio centrale prosegue diritto. Il loro incrocio individua l’immagine.',
'Indichiamo con p la distanza dell’oggetto reale e con q quella dell’immagine, positiva sul lato di uscita. Per una lente sottile in approssimazione parassiale vale 1/f = 1/p + 1/q. Isoliamo il reciproco incognito.',
'1/q = (1/8 − 1/16) cm⁻¹ = (2 − 1)/16 cm⁻¹ = 1/16 cm⁻¹',
'Il reciproco di q è 1/16 per centimetro. Invertendo otteniamo q = 16 cm. Il segno positivo indica un’immagine reale. La figura conferma la simmetria fra l’oggetto posto a due focali e l’immagine capovolta.',
'16 cm sul lato di uscita','La distanza focale indica dove convergono raggi paralleli all’asse. Qui i raggi partono da un oggetto a distanza finita.',
'Sposta l’oggetto a 24 cm dalla stessa lente. A quale distanza va lo schermo?',
'1/q = (3/24 − 1/24) cm⁻¹ = 1/12 cm⁻¹. La distanza cercata è q = 12 cm.'),
('Ripasso integrato','Il tempo fra due sensori','Q001','L01',1,
'Due sensori sono distanti 30 cm. Un segnale acustico attraversa il tratto d’acqua a 1500 m/s. Il primo sensore avvia il cronometro e il secondo lo ferma. Qual è la lettura in µs?',[],
'Quante volte il segnale attraversa il tratto cronometrato?',
'Il cronometro si arresta in B. Il tragitto conteggiato va soltanto da A a B.',
'Assumiamo un percorso diretto, velocità costante e ritardi strumentali trascurabili. La velocità è in metri al secondo, quindi scriviamo la distanza in metri. Poiché 100 cm corrispondono a 1 m, 30 cm equivalgono a 0,30 m.',
't = d/v = 0,30 m / (1500 m/s) = 0,0002 s',
'Per calcolare a mente, scrivi 0,30 come 3/10. Ottieni 3/15 000 = 1/5000 di secondo. Un secondo contiene un milione di microsecondi, quindi la lettura è 1 000 000 / 5000 = 200 µs.',
'200 µs','Raddoppiare la distanza sarebbe corretto per un’andata e ritorno. Qui i due eventi avvengono in punti diversi.',
'Allontana i sensori fino a 45 cm, senza cambiare il mezzo. Quanto tempo leggi?',
'La distanza diventa una volta e mezza quella iniziale. A velocità costante anche il tempo si moltiplica per 1,5. Si ottengono 300 µs.')]

STYLE="""
*{box-sizing:border-box}html{background:#e7ebe8;color:#152f39;font:17px/1.5 system-ui,sans-serif}
body{margin:0}nav,article{max-width:48rem;margin:auto}
nav{display:flex;justify-content:space-evenly;align-items:center;gap:.25rem;padding:.6rem}
nav a{color:#1548a2;font-weight:bold;padding:.65rem .45rem}
article{background:#fffef9;margin-bottom:1.5rem;padding:clamp(1rem,5vw,3rem);border-top:5px solid #1548a2}
header,footer{display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:.3em;font-size:.82em;font-weight:bold}
header{color:#1548a2}footer{margin-top:1.1em;border-top:1px solid #9aabb0;padding-top:.55em;color:#405961}
h1{font:700 2.1rem/1.1 Georgia,serif;letter-spacing:-.025em;margin:.5em 0}
h2{font-size:1.15em;margin:.65em 0 .15em}
p,ol,figure{margin:.62em 0}
ol{padding-left:1.5em}li::marker{color:#1548a2;font-weight:700}
.hint,.error{padding:.25em .75em;border-left:4px solid #1548a2}
.error{border-color:#b2381e}.error b{color:#983216}
svg{display:block;width:100%;max-width:30rem;margin:auto}
figcaption{font-size:.9em;color:#365360;text-align:center}
.formula{font:700 1.13em/1.45 Georgia,serif;color:#1548a2;text-align:center;border-block:1px solid #b4c7c8;padding:.45em .25em}
.answer{font-weight:bold;color:#1548a2}section{border-top:2px solid #152f39;margin-top:1.25em}
input{width:1.22em;height:1.22em;accent-color:#1548a2}
label{display:inline-block;cursor:pointer;padding:.65em .35em;color:#1548a2;font-weight:bold}
input:not(:checked)+label+div{display:none}input:focus-visible+label{outline:2px solid #1548a2}
@media(max-width:480px){h1{font-size:1.65rem}html{font-size:16px}svg{width:109%;margin-left:-4.5%}header,footer{font-size:.77em}}
@page{size:A4;margin:12mm 16mm}
@media print{html,body,article{background:#fff;font:10.8pt/1.36 Arial,sans-serif}
article{margin:0;padding:3mm 0 0;max-width:none;border-width:3px}
article+article{break-before:page}
nav,input,label{display:none}input:not(:checked)+label+div{display:block}
svg{width:115mm;max-width:none;height:34mm;margin:auto}h1{font-size:23pt;margin:.29em 0}
p,figure,ol{margin:.42em 0}h2,section{margin-top:.6em}section,figure,footer{break-inside:avoid}
ol{columns:2;column-gap:2.2em}li{break-inside:avoid}footer{font-size:9pt}}
article{overflow-wrap:anywhere}
.extra p,.bonus p{white-space:pre-line}
.appendix{display:none}
.extra h2{color:#1548a2}
@media print{
.appendix{display:block}
.extra{display:none}
.bonus{break-inside:avoid;page-break-inside:avoid;border-top:1px solid #536971;padding-top:2mm;margin-top:6mm}
.bonus h2{font-size:13pt;color:#1548a2;margin-top:1mm}.bonus p{margin:.5em 0}
.bonus .solution{border-left:3px solid #1548a2;padding-left:3mm}
.write{height:12mm;border-bottom:1px dotted #536971;margin-bottom:4mm}
}
"""

def document(hints,extras=None):
    if not isinstance(hints,dict) or any(k not in [f'C{i}' for i in range(1,7)] or not isinstance(v,str) for k,v in hints.items()):
        raise ValueError('Usa un oggetto con chiavi da C1 a C6 e frasi in formato testo.')
    if extras is None:
        extras={}
    if not isinstance(extras,dict) or any(k not in [f'C{i}' for i in range(1,7)] or
        not isinstance(pair,dict) or set(pair)!={'prova','soluzione'} or
        any(not isinstance(value,str) or not value.strip() for value in pair.values())
        for k,pair in extras.items()):
        raise ValueError('Per ciascun corso presente usa due testi non vuoti, prova e soluzione.')
    appendix=[]
    buf=['<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Fisica per Medicina · Sei problemi guidati</title><style>',STYLE,'</style></head><body><nav aria-label="Scegli il microcorso">']
    buf.extend(f'<a href="#C{i}" aria-label="C{i} {c[0]}">C{i}</a>' for i,c in enumerate(cards,1))
    buf.append('</nav><main>')
    for i,card in enumerate(cards,1):
        c=f'C{i}'
        area,title,q,lesson,v,prompt,options,default,caption,first,eq,second,answer,error,variant,solution=card
        hint=escape(hints.get(c,'').strip() or default)
        choices='<ol type="A">'+''.join('<li>'+a+'</li>' for a in options)+'</ol>' if options else ''
        extra=''
        if c in extras:
            prova,check=(escape(extras[c][k].strip()) for k in ('prova','soluzione'))
            extra=f'''<section class="extra"><h2>Terza prova</h2><p>{prova}</p>
<input type="checkbox" id="e{i}" aria-controls="check{i}"><label for="e{i}">Verifica la terza prova</label>
<div id="check{i}"><p><b>Soluzione</b> · {check}</p></div></section>'''
            appendix.append(f'''<section class="bonus"><h2>{c} · {title}</h2><p>{prova}</p>
<div class="write"></div><p class="solution"><b>Soluzione</b> · {check}</p></section>''')
        buf.append(f'''<article id="{c}" aria-labelledby="{c}-title">
<header><span>{c} · {area}</span><span>FISICA PER MEDICINA · BOZZA</span></header>
<h1 id="{c}-title">{title}</h1><p>{prompt}</p>{choices}
<p class="hint"><b>Prima di calcolare</b> · {hint}</p>
<input type="checkbox" id="s{i}" aria-controls="ris{i}"><label for="s{i}">Mostra la soluzione guidata</label>
<div id="ris{i}"><figure>{fig(i)}<figcaption>{caption}</figcaption></figure>
<h2>Il ragionamento</h2><p>{first}</p><p class="formula">{eq}</p><p>{second}</p>
<p class="answer">Risposta · {answer}</p><p class="error"><b>Errore frequente</b> · {error}</p></div>
<section><h2>Ora prova da solo</h2><p>{variant}</p>
<input type="checkbox" id="v{i}" aria-controls="var{i}"><label for="v{i}">Controlla la variante</label>
<div id="var{i}"><p><b>Verifica</b> · {solution}</p></div></section>
{extra}
<footer><span>CRIC · {c}-{q} · ed. {v} · {c}-{lesson}</span><span>Scheda {i} / 6</span></footer>
</article>''')
    for j in range(0,len(appendix),3):
        buf.append(f'''<article class="appendix"><header><span>APPENDICE · {j//3+1} / {(len(appendix)+2)//3}</span><span>FISICA PER MEDICINA · BOZZA</span></header>
<h1>Terza prova</h1><p>Copri la soluzione e scrivi il primo passaggio. Prima di controllare, spiega a voce perché hai scelto quel procedimento.</p>
{''.join(appendix[j:j+3])}</article>''')
    return ''.join(buf)+'</main></body></html>\n'

if __name__=='__main__':
    if len(sys.argv) not in (2,3,4):raise SystemExit('python3 render.py out.html [hints.json [extras.json]]')
    tips=json.loads(Path(sys.argv[2]).read_text(encoding='utf-8')) if len(sys.argv)>=3 else {}
    extras=json.loads(Path(sys.argv[3]).read_text(encoding='utf-8')) if len(sys.argv)==4 else None
    Path(sys.argv[1]).write_text(document(tips,extras),encoding='utf-8')
