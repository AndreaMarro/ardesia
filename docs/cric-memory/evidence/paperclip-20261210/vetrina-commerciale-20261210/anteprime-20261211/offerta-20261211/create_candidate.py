#!/usr/bin/env python3
"""Build a preview-only offer increment from the verified 08227b5 site."""
from pathlib import Path
from html.parser import HTMLParser
from html import escape
from urllib.parse import quote
from datetime import datetime
from zoneinfo import ZoneInfo
import argparse, hashlib, json, re, shutil

ROOT = Path(__file__).resolve().parent
arguments = argparse.ArgumentParser(description=__doc__)
arguments.add_argument('base', type=Path, help='Verified, clean 39-file site rebuilt from the prior dossier')
arguments.add_argument('destination', type=Path, help='A new bundle directory; existing directories are refused')
args = arguments.parse_args()
BASE, BUNDLE = args.base.resolve(), args.destination.resolve()
if BUNDLE.exists():
    raise SystemExit('Choose a new bundle directory; existing files are not overwritten')
source_manifest = json.loads((ROOT / 'source-manifest.json').read_text())
actual_source = {f.relative_to(BASE).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest() for f in BASE.rglob('*') if f.is_file()}
if actual_source != source_manifest['files']:
    raise SystemExit('The input differs from the verified 39-file source')
BUNDLE.mkdir(parents=True)
OUT = BUNDLE / 'site'
SOURCE_SHA = '08227b5b959fa33e3adceae7f7d6e151e0d5991f'
ORIGIN = 'https://cric.studio'
original = (BASE / 'index.html').read_text()

class CourseBlocks(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.source, self.blocks, self.depth, self.start, self.current = source, {}, 0, None, None
        self.lines = [0]
        for line in source.splitlines(keepends=True): self.lines.append(self.lines[-1] + len(line))
    def source_offset(self):
        line, col = self.getpos(); return self.lines[line - 1] + col
    def handle_starttag(self, tag, attrs):
        if tag != 'details': return
        attrs = dict(attrs)
        if self.depth: self.depth += 1
        elif attrs.get('id') in {f'c{i}' for i in range(1, 7)}:
            self.depth, self.start, self.current = 1, self.source_offset(), attrs['id']
    def handle_endtag(self, tag):
        if tag == 'details' and self.depth:
            self.depth -= 1
            if not self.depth: self.blocks[self.current] = self.source[self.start:self.source_offset()+len('</details>')]

parser = CourseBlocks(original); parser.feed(original)
assert len(parser.blocks) == 6
titles = ['Strumenti e meccanica', 'Fluidi', 'Termodinamica', 'Elettricità e magnetismo', 'Onde, ottica e radiazioni', 'Ripasso complessivo']
descriptions = [
    'Misure, grafici, forze ed energia: parti dai dati e scegli le relazioni che servono.',
    'Pressione, portata e viscosità: distingui ciò che cambia da ciò che resta costante.',
    'Calore, gas e primo principio: segui gli scambi di energia e dai un significato ai segni.',
    'Campi, tensioni e circuiti: collega il disegno alle leggi e ai calcoli.',
    'Onde, luce e radiazioni: interpreta le grandezze, scegli il modello e controlla le unità.',
    'Collega gli argomenti, affronta problemi misti e allena il controllo dei risultati.'
]
sample_titles = ['L’accelerazione media', 'La differenza di pressione', 'La temperatura di una miscela', 'Due resistori in parallelo', 'La frequenza di una corda', 'La potenza utile di una pompa']
courses = []
for n in range(1, 7):
    block = parser.blocks[f'c{n}']
    question = re.search(r'<p class="question">(.*?)</p>', block, re.S).group(1)
    answer = re.search(r'<details class="sample-answer">(.*?)</details>', block, re.S).group(1)
    answer = answer.replace('<summary>Segui la spiegazione</summary>', '<summary>Apri la spiegazione completa</summary>')
    topics = re.search(r'<p class="topics">(.*?)</p>', block, re.S).group(1)
    courses.append({'id': f'c{n}', 'code': f'C{n}', 'title': titles[n-1], 'description': descriptions[n-1],
                    'sampleTitle': sample_titles[n-1], 'questionHtml': question, 'answerHtml': answer,
                    'topicsHtml': topics, 'priceEUR': 55 if n == 6 else 39, 'meetings': 6 if n == 6 else 4,
                    'minutesPerMeeting': 90, 'hours': 9 if n == 6 else 6})

def wa(course=None):
    if course:
        message = f"Ciao Andrea, vorrei conoscere le prossime date di {course['code']} — {course['title']}: {course['meetings']} incontri da 90 minuti ({course['hours']} ore), {course['priceEUR']} €, materiali inclusi."
    else: message = 'Ciao Andrea, vorrei conoscere le prossime date dei microcorsi di Fisica per Medicina.'
    return 'https://wa.me/393461653930?text=' + quote(message, safe='')

def header():
    return '<a class="skip" href="#contenuto">Vai al contenuto</a><header><div class="wrap mast"><a class="brand" href="/" aria-label="CRIC · Andrea Marro, pagina iniziale"><img src="/assets/segno.svg" width="38" height="38" alt="">Cric<span>·</span>Andrea Marro</a><nav aria-label="Navigazione principale"><a href="/#programma">Microcorsi e costi</a><a href="/#libro">Il libro</a><a href="/diario/">Il diario</a><a href="/#recensioni">Andrea e le recensioni</a></nav></div></header>'

def footer():
    return '<footer><div class="wrap foot"><span>Ardesia–CRIC · Andrea Marro</span><a href="/#programma">Programma e costi</a><a href="/materiali/">Anteprima dei materiali</a><a href="#contenuto">Torna in alto ↑</a></div></footer>'

def document(title, description, body, path='/', og='/assets/copertina.webp'):
    return f'''<!doctype html>
<html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)}</title><meta name="description" content="{escape(description, quote=True)}"><meta name="theme-color" content="#f8f6ee"><link rel="canonical" href="{ORIGIN}{path}"><meta property="og:url" content="{ORIGIN}{path}"><meta property="og:locale" content="it_IT"><meta property="og:site_name" content="Cric · Andrea Marro"><meta property="og:type" content="website"><meta property="og:title" content="{escape(title, quote=True)}"><meta property="og:description" content="{escape(description, quote=True)}"><meta property="og:image" content="{ORIGIN}{og}"><meta property="og:image:alt" content="Anteprima dei materiali di Fisica per Medicina"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="/assets/segno.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/edizione.css"><link rel="stylesheet" href="/assets/offerta.css"></head><body>{header()}<main id="contenuto">{body}</main>{footer()}<script src="/assets/anteprima.js" defer></script><script src="/assets/offerta.js" defer></script></body></html>\n'''

def offer(c):
    return f'<span class="price">{c["priceEUR"]} <span>€</span></span><span class="offer-duration">{c["meetings"]} incontri da 90 minuti · {c["hours"]} ore</span><span class="offer-included">Online in diretta · materiali inclusi</span>'

def card(c):
    return f'''<article class="course-card" id="{c['id']}" data-reveal><p class="label">{c['code']} · Microcorso</p><h3>{c['title']}</h3><p class="course-purpose">{c['description']}</p><p class="course-topics">{c['topicsHtml']}</p><div class="course-offer">{offer(c)}</div><a class="btn" href="/prove/{c['id']}/">Apri la prova di {c['code']} <span aria-hidden="true">→</span></a><a class="line course-dates" href="{wa(c)}">Chiedi le prossime date <span aria-hidden="true">↗</span></a></article>'''

def extract_section(identifier):
    return re.search(r'<section\b[^>]*id="'+identifier+r'".*?</section>', original, re.S).group(0)

book = extract_section('libro').replace('<section class="tint"', '<section class="tint" data-reveal')
book = book.replace('href="#programma">Prova un esercizio spiegato', 'href="/prove/c2/">Apri la prova sui fluidi')
sources = [
    (72, 'Stevino e la pressione in profondità', 'Teoria, esempio svolto e domanda', 'variation-of-pressure-with-depth-in-a-fluid'),
    (73, 'Il manometro a U: due colonne a confronto', 'Figura, dislivello e misura della pressione', 'gauge-pressure-absolute-pressure-and-pressure-measurement'),
    (74, 'Pascal: forza, area e spostamento', 'Teoria, verifica del rapporto e domanda', 'pascals-principle')
]
source_titles = {72: 'Pressione e profondità', 73: 'Pressione relativa, assoluta e manometri', 74: 'Pascal e il rapporto fra forze e aree'}
book_guide = '<div class="wrap book-links" data-reveal><p class="label">I collegamenti, spiegati</p><h3>Dove portano i rimandi del libro?</h3><p>Nel PDF puoi passare fra le tre pagine e aprire le fonti pubbliche. Qui trovi gli stessi riferimenti con il loro argomento.</p><ol class="book-link-list">'
for i, (page, title, kind, slug) in enumerate(sources, 1):
    book_guide += f'<li><div><h4>{title}</h4><p>{kind} · prova pubblica</p></div><div><a href="/estratto-fluidi.pdf#page={i}">Apri pagina {page} nell’estratto PDF</a><a href="https://pressbooks.bccampus.ca/collegephysics/chapter/{slug}/" rel="noopener">{source_titles[page]} <span class="link-context">College Physics · fonte pubblica in inglese ↗</span></a></div></li>'
book_guide += '</ol><details class="book-scope"><summary>E gli altri codici stampati sulla pagina?</summary><p>C2.09, C6.02 e Laboratorio 1 indicano altre parti del percorso completo: rispettivamente un argomento, il ripasso e un’attività. Questi contenuti non sono compresi nelle tre pagine di prova. I rimandi all’indice e alle fonti del manuale completo non aprono altre sezioni in questo estratto.</p></details></div>'
book = book.replace('</section>', book_guide + '</section>')

reviews = extract_section('recensioni').replace('<section class="tint"', '<section class="tint" data-reveal')

hero = '''<section class="wrap hero offer-hero"><div><p class="label">Fisica per Medicina · Semestre 2026/27</p><h1>Fisica per<br><em>Medicina.</em></h1><p class="offer-headline">Microcorsi online in diretta · <strong>da 39 €</strong> · materiali inclusi</p><p class="lead">Capisci da dove partire, perché scegli una formula e come controlli il risultato. Con Andrea Marro, lavorando sui problemi un passaggio alla volta.</p><p class="hero-prices">C1–C5: <strong>39 € per corso</strong>, 4 incontri da 90 minuti.<br>C6: <strong>55 €</strong>, 6 incontri da 90 minuti.</p><div class="teacher-inline"><img src="/assets/andrea-marro.webp" width="54" height="54" alt="Andrea Marro"><div><strong>Andrea Marro</strong><span>Il docente dei sei microcorsi</span></div></div><div class="actions"><a class="btn" href="#programma">Scegli e prova un corso <span aria-hidden="true">→</span></a><a class="line" href="#libro">Sfoglia il libro <span aria-hidden="true">→</span></a></div></div><figure class="book"><a href="#libro" aria-label="Vai all’anteprima di tre pagine del libro"><img class="sheet" src="/assets/estratto-pagina-73.webp" width="856" height="1254" alt=""><img class="cover" src="/assets/copertina.webp" width="1024" height="1536" alt="Copertina del manuale Fisica per Medicina"></a><figcaption>Il manuale ha 233 pagine.<br>Qui puoi sfogliarne tre e aprire l’estratto PDF.</figcaption></figure></section>'''
catalog = '<section class="wrap course-section" id="programma"><div class="section-heading" data-reveal><div><p class="label">Scegli l’argomento che ti serve</p><h2>Sei microcorsi.<br>Sei prove da aprire.</h2></div><p>Ogni scheda mostra programma, durata e costo. Apri l’esempio del corso prima di chiedere le prossime date: non serve registrarti.</p></div><div class="course-grid">' + ''.join(card(c) for c in courses) + '</div><p class="catalog-note">C1–C5 durano 6 ore ciascuno; C6 dura 9 ore. I materiali del corso sono inclusi nel prezzo indicato. Le date dei prossimi incontri sono da confermare con Andrea.</p></section>'
method = '''<section class="wrap method-section" id="metodo" data-reveal><div class="section-heading"><div><p class="label">Come lavoriamo</p><h2>Prima il problema.<br>Poi il perché.</h2></div><p>Le prove mostrano il modo di spiegare: dati, ipotesi, scelta della legge, calcoli e controllo del risultato. Puoi seguirle dall’inizio alla fine.</p></div><div class="method-grid"><article><span class="step-number">01</span><h3>Metti a fuoco i dati</h3><p>Riconosci le grandezze, rendi compatibili le unità e dichiari le ipotesi.</p><a class="line" href="/prove/c1/">Prova con velocità e tempo →</a></article><article><span class="step-number">02</span><h3>Collega modello e calcolo</h3><p>La formula arriva dopo aver capito quale relazione descrive il problema.</p><a class="line" href="/prove/c4/">Segui un circuito in parallelo →</a></article><article><span class="step-number">03</span><h3>Controlla e riprendi</h3><p>Interpreti il risultato e ritrovi il punto da rivedere, anche quando hai usato un aiuto.</p><a class="line" href="/diario/">Guarda il diario di esempio →</a></article></div></section>'''
diary = '''<section class="diary-showcase tint" id="diario" data-reveal><div class="wrap split"><div><p class="label">Il diario degli errori</p><h2>Ritrova il punto<br>da riprendere.</h2><p>Errore, suggerimento e risposta in autonomia raccontano cose diverse. Nel diario di esempio puoi seguire quattro tentativi sullo stesso problema.</p><p class="smallprint">È una dimostrazione con dati inventati, distinta da un quaderno personale.</p><a class="btn" href="/diario/">Esplora i quattro tentativi <span aria-hidden="true">→</span></a></div><figure><picture><source media="(max-width:560px)" srcset="/media/diario-mobile.webp"><img class="diarypic" src="/media/diario-desktop.webp" loading="lazy" width="2340" height="1182" alt="Diario di esempio con quattro tentativi datati sul problema della portata"></picture><figcaption>Un esempio reale dell’interfaccia, con tentativi dimostrativi.</figcaption></figure></div></section>'''
materials = '''<section class="wrap notebook-preview" id="notebook" data-reveal><div><p class="label">I materiali, prima di scegliere</p><h2>Libro, esercizi<br>e fonti da ritrovare.</h2><p>Il libro accompagna il ragionamento con figure e domande. I notebook organizzano i materiali e i riferimenti per argomento, così puoi ripartire dal punto che ti serve.</p><a class="btn" href="/materiali/">Guarda l’anteprima dei materiali <span aria-hidden="true">→</span></a></div><div class="notebook-map"><p class="label">Che cosa puoi aprire qui</p><ol class="notebook-contents"><li><span>Tre pagine originali del libro</span><p>Stevino, il manometro a U e il principio di Pascal, con i riferimenti alle fonti.</p></li><li><span>Un esercizio spiegato per microcorso</span><p>Prima provi il ragionamento, poi apri tutti i passaggi della soluzione.</p></li><li><span>Un diario dimostrativo</span><p>Quattro tentativi datati, con l’aiuto e l’autonomia tenuti distinti.</p></li></ol></div></section>'''
family = '''<section class="wrap family-section" data-reveal><p class="label">Per studenti e famiglie</p><h2>Una scelta<br>con elementi chiari.</h2><div class="family-grid"><p>Chi studia sceglie l’argomento su cui lavorare. Chi sostiene il percorso può vedere il docente, il programma, la durata, il costo e un esempio completo prima di decidere.</p><p>Non serve conoscere già tutta la fisica per esplorare le prove. Se hai un dubbio su quale microcorso scegliere, scrivi ad Andrea da una scheda: il messaggio indica già il corso e le sue condizioni.</p></div></section>'''
faq = '''<section class="wrap faq" id="domande" data-reveal><div><p class="label">Prima di iniziare</p><h2>Le cose utili<br>da sapere.</h2></div><div><details><summary>Quanto costa un microcorso?</summary><p>Ogni microcorso da C1 a C5 costa 39 € e comprende quattro incontri da 90 minuti, per un totale di 6 ore. C6 costa 55 € e comprende sei incontri da 90 minuti, per un totale di 9 ore. In entrambi i casi i materiali del corso sono inclusi.</p></details><details><summary>Le lezioni sono registrate o in diretta?</summary><p>I microcorsi si svolgono online in diretta con Andrea. Le date dei prossimi incontri vengono comunicate prima dell’iscrizione. Su questo sito trovi prove da leggere e sfogliare.</p></details><details><summary>Che cosa posso provare senza iscrivermi?</summary><p>Puoi aprire un esercizio spiegato per ciascun corso, sfogliare tre pagine originali del libro, leggere le fonti collegate all’estratto e seguire il diario dimostrativo. Non serve un account.</p></details><details><summary>Devo seguire tutti e sei i corsi?</summary><p>Puoi valutare il microcorso che risponde al tuo bisogno. C1 parte da strumenti e meccanica; C6 collega più argomenti nel ripasso complessivo. Se vuoi chiarire da dove iniziare, il contatto dalla scheda indica ad Andrea il corso che stai valutando.</p></details><details><summary>Il diario di esempio è il mio diario personale?</summary><p>No. Le date e i tentativi mostrati qui sono dimostrativi. Servono a spiegare come distinguere un errore, un aiuto, una risposta autonoma e una ripresa a distanza.</p></details></div></section>'''
contact = f'''<section class="wrap contact" id="contatti" data-reveal><div><p class="label">Il prossimo passo</p><h2>Chiedi le date.<br>Decidi con calma.</h2></div><div><p>Hai visto un esempio e vuoi capire quando si svolge il corso? Apri la scheda che ti interessa: il messaggio ad Andrea include già argomento, durata e prezzo.</p><a class="btn" href="#programma">Torna ai microcorsi <span aria-hidden="true">↑</span></a><a class="line contact-general" href="{wa()}">Ho una domanda sul percorso <span aria-hidden="true">↗</span></a></div></section>'''

OUT.mkdir()
assets = ['assets/andrea-marro.webp','assets/anteprima.js','assets/baskervville-OFL.txt','assets/baskervville1.woff2','assets/copertina.webp','assets/edizione.css','assets/estratto-1.png','assets/estratto-2.png','assets/estratto-3.png','assets/estratto-pagina-73.webp','assets/segno.svg','assets/worksans-OFL.txt','assets/worksans2.woff2','media/diario-desktop.webp','media/diario-mobile.webp','estratto-fluidi.pdf']
for name in assets:
    target=OUT/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(BASE/name,target)
(OUT/'assets/offerta.css').write_text((ROOT/'offerta.css').read_text())
(OUT/'assets/offerta.js').write_text((ROOT/'offerta.js').read_text())
(OUT/'index.html').write_text(document('Fisica per Medicina · Microcorsi online da 39 € con Andrea Marro', 'Sei microcorsi online in diretta. C1–C5 a 39 €, C6 a 55 €, materiali inclusi. Apri una prova per corso, il libro e il diario di esempio.', hero+catalog+method+book+diary+materials+reviews+family+faq+contact))

for c in courses:
    path=f'/prove/{c["id"]}/';directory=OUT/path.strip('/');directory.mkdir(parents=True)
    next_course=courses[int(c['id'][1]) % 6]
    body=f'''<section class="wrap trial-hero"><a class="back dark-text" href="/#{c['id']}">← Torna alla scheda di {c['code']}</a><p class="label">Prova gratuita · {c['code']}</p><h1>{c['title']}</h1><p class="lead">{c['description']}</p><div class="trial-offer">{offer(c)}</div></section><section class="wrap trial-layout"><article class="trial-question"><p class="label">Un esercizio, tutti i passaggi</p><h2>{c['sampleTitle']}</h2><p class="question">{c['questionHtml']}</p><p class="trial-prompt">Prova a rispondere prima di aprire la spiegazione. Parti dai dati e chiediti quali ipotesi servono.</p><details class="sample-answer">{c['answerHtml']}</details><p class="smallprint">Questa prova mostra un solo esempio del microcorso. Puoi leggerla senza registrarti; qui non viene salvato un tentativo personale.</p></article><aside class="trial-aside"><p class="label">Il microcorso completo</p><h3>{c['code']} · {c['title']}</h3><p>{c['topicsHtml']}</p><p><strong>{c['priceEUR']} €</strong> · {c['meetings']} incontri da 90 minuti · {c['hours']} ore</p><p>Online in diretta, materiali inclusi. Le prossime date sono da confermare con Andrea.</p><a class="btn" href="{wa(c)}">Chiedi le prossime date <span aria-hidden="true">↗</span></a><a class="line" href="/#programma">Confronta tutti i microcorsi →</a></aside></section><section class="wrap trial-next" data-reveal><p>Vuoi esplorare un altro argomento?</p><a class="line" href="/prove/{next_course['id']}/">Apri la prova di {next_course['code']} · {next_course['title']} →</a><a class="line" href="/#libro">Sfoglia le tre pagine del libro →</a></section>'''
    (directory/'index.html').write_text(document(f"{c['code']} · {c['title']} — prova gratuita", f"Prova un esercizio di {c['title']} e leggi tutti i passaggi. Microcorso online: {c['priceEUR']} €, {c['hours']} ore, materiali inclusi.", body, path))

diary_original=(BASE/'diario/index.html').read_text()
walk=re.search(r'<section class="wrap diary-walk">.*?</section>',diary_original,re.S).group(0)
walk=walk.replace('<section class="wrap diary-walk">','<section class="wrap diary-walk" id="esempio" data-reveal>')
walk=walk.replace('<h3>In autonomia</h3><p>Il passaggio viene ripetuto senza suggerimenti.</p>', '<h3>Senza suggerimenti</h3><p>Il passaggio viene ripetuto senza suggerimenti registrati nella piattaforma.</p>')
walk=walk.replace('<h3>Riuscito a distanza</h3><p>Il problema viene ripreso dopo qualche giorno.</p>', '<h3>Ripreso dopo tre giorni</h3><p>Il problema viene ripreso tre giorni dopo il tentativo precedente.</p>')
walk=walk.replace('</ol></section>', '</ol><p class="smallprint">Il diario distingue gli aiuti registrati nella piattaforma. Riprendere lo stesso problema non dimostra da solo che saprai risolverne altri o che la preparazione sia completa.</p></section>')
diary_body='''<section class="wrap diary-hero"><a class="back dark-text" href="/#programma">← Ai microcorsi</a><p class="label">Anteprima · Il diario degli errori</p><h1>Riesci a rifarlo<br><em>da solo?</em></h1><p class="lead">Segui quattro tentativi sullo stesso problema. Un errore sulle unità, un suggerimento, una risposta senza suggerimenti registrati e una ripresa dopo tre giorni restano distinguibili.</p><a class="btn" href="#esempio">Esplora i quattro tentativi <span aria-hidden="true">↓</span></a><p class="smallprint">Dimostrazione con dati inventati. Questa pagina non è un quaderno personale e non registra le tue risposte.</p></section>'''+walk+'''<section class="tint" id="dimostrazione" data-reveal><div class="wrap trial-layout"><article><p class="label">Il ragionamento del caso</p><h2>Prima di sottrarre,<br>allinea le unità.</h2><p>Per un liquido incomprimibile, in regime stazionario e in un raccordo senza fughe, la portata in ingresso è uguale alla somma delle portate in uscita.</p><ol class="solution-steps"><li><strong>Porta le portate alla stessa unità.</strong><p>840 mL/min diviso 60 dà 14 mL/s.</p></li><li><strong>Scrivi il bilancio.</strong><p>La portata del secondo ramo è 36 − 14 = 22 mL/s.</p></li><li><strong>Controlla il risultato.</strong><p>14 + 22 = 36 mL/s: le due uscite ricompongono la portata in ingresso.</p></li></ol></article><aside class="trial-aside"><h3>Che cosa racconta il diario?</h3><p>Un suggerimento usato e un risultato ottenuto senza aiuti sono eventi diversi. Ripetere il problema dopo qualche giorno aggiunge una nuova osservazione: non certifica da solo la padronanza di tutti i fluidi.</p><a class="btn" href="/prove/c2/">Apri un’altra prova sui fluidi →</a><a class="line" href="/#c2">Vedi C2, durata e costo →</a></aside></div></section>'''
(OUT/'diario').mkdir();(OUT/'diario/index.html').write_text(document('Il diario degli errori · Una prova da esplorare', 'Quattro tentativi dimostrativi sul problema della portata. Distingui errore, aiuto, autonomia e ripresa a distanza.',diary_body,'/diario/','/media/diario-desktop.webp'))

materials_body='''<section class="wrap trial-hero"><a class="back dark-text" href="/#notebook">← Alla presentazione dei materiali</a><p class="label">Anteprima dei materiali</p><h1>Vedi che cosa<br><em>puoi usare.</em></h1><p class="lead">Tre pagine originali, sei esempi spiegati e un diario dimostrativo. Sono prove pubbliche per capire come sono costruiti i materiali del percorso.</p></section><section class="wrap materials-grid"><article><p class="label">Il libro</p><h2>Teoria, figure<br>e domande.</h2><p>Il manuale comprende 233 pagine. L’estratto pubblico mostra Stevino, il manometro a U e Pascal: tre pagine autentiche con i loro riferimenti.</p><a class="btn" href="/estratto-fluidi.pdf">Apri l’estratto PDF di tre pagine →</a><a class="line" href="/#libro">Sfoglia le pagine sul sito →</a></article><article><p class="label">Gli esercizi</p><h2>Il risultato<br>e il ragionamento.</h2><p>Per ogni microcorso puoi leggere una domanda e aprire la soluzione completa. Le ipotesi, le unità e il controllo del risultato rimangono visibili.</p><a class="btn" href="/#programma">Scegli una delle sei prove →</a></article><article><p class="label">I notebook</p><h2>Materiali e fonti,<br>per argomento.</h2><p>I notebook organizzano i riferimenti e i materiali del corso. In questa anteprima puoi aprire le fonti del libro citate nelle tre pagine di prova; il notebook completo non è navigabile qui. Queste fonti non sono l’elenco completo dei documenti dei notebook.</p><a class="line" href="#fonti">Vedi le fonti del campione →</a></article><article><p class="label">Il diario</p><h2>Una traccia<br>da cui ripartire.</h2><p>La dimostrazione distingue quattro tentativi e l’aiuto usato. I dati sono inventati: puoi esplorare il metodo senza aprire un quaderno personale.</p><a class="btn" href="/diario/">Esplora il diario di esempio →</a></article></section><section class="wrap source-preview" id="fonti" data-reveal><p class="label">Le fonti dell’estratto</p><h2>Approfondimenti<br>con un argomento preciso.</h2><p>Questi collegamenti aprono capitoli pubblici di College Physics, ospitati da BCcampus, in inglese. Sono fonti esterne; non aprono un’attività personale di CRIC.</p><ul class="source-list">'''
for page,title,kind,slug in sources:
    materials_body+=f'<li><a href="https://pressbooks.bccampus.ca/collegephysics/chapter/{slug}/" rel="noopener">{source_titles[page]} <span aria-hidden="true">↗</span></a><p>Fonte della pagina {page} dell’estratto · capitolo pubblico in inglese.</p></li>'
materials_body+='</ul></section>'
(OUT/'materiali').mkdir();(OUT/'materiali/index.html').write_text(document('Anteprima dei materiali · Fisica per Medicina', 'Esplora tre pagine del libro, sei esercizi spiegati, il diario dimostrativo e le fonti pubbliche dell’estratto.',materials_body,'/materiali/'))

now=datetime.now(ZoneInfo('Europe/Rome')).isoformat()
(BUNDLE/'courses.json').write_text(json.dumps({'recordedAt':now,'sourceCommit':SOURCE_SHA,'scientificSourceIndexSha256':hashlib.sha256((BASE/'index.html').read_bytes()).hexdigest(),'priceAuthorization':'Explicit user confirmation relayed by coordinator on 11 December 2026: C1–C5 39 EUR, four 90-minute meetings; C6 55 EUR, six 90-minute meetings; materials included; cohort dates not confirmed.','courses':courses},ensure_ascii=False,indent=2)+'\n')
manifest={'observedAt':now,'timezone':'Europe/Rome','baseSourceCommit':SOURCE_SHA,'status':'LOCAL_CANDIDATE_NOT_DEPLOYED','canonicalOrigin':ORIGIN,'fullManualIncluded':False,'spokenVideosIncluded':False,'files':{f.relative_to(OUT).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(OUT.rglob('*')) if f.is_file()}}
manifest['fileCount']=len(manifest['files']);(BUNDLE/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'files':manifest['fileCount'],'courses':len(courses),'site':str(OUT),'sourceCommit':SOURCE_SHA,'status':manifest['status']}))
