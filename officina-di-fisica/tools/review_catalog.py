"""Build the review map from the candidate's actual native and editorial indexes.

This is a read-only projection of the product sources, not a publication path.
Run ``python3 tools/review_catalog.py`` from officina-di-fisica after changing a
source. ``--check`` verifies the committed catalog and the HTML guide without
writing. Native course reuse is represented once; sealed exam questions link
to their real PDF container instead of the incompatible single-practice route.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
from html import escape
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "preview/daiana/catalogo.json"
GUIDE_MD = ROOT / "preview/daiana/guida-rapida.md"
GUIDE_HTML = ROOT / "preview/daiana/guida-rapida.html"
SCHEMA = "cric-review-catalog/1"
VERSION = "2026-12-07.3"
SOURCE_PREFIX = "officina-di-fisica/"
QUICK_NATIVE = {"C1-L001", "C2-E007", "LAB-C3", "C4-M-formula", "C5-L10", "C6-Q001"}

KINDS = {
    "lesson": "Lezione", "example": "Esempio svolto", "question": "Quesito",
    "experiment": "Esperienza di lezione", "bench": "Banco guidato",
    "lab": "Laboratorio", "method": "Formule e grafici",
}
GOALS = {
    "lesson": "Leggi un passaggio e prova a spiegarlo con parole tue. Annota ciò che hai compreso, ciò che manca e il punto a cui ti riferisci.",
    "example": "Segui il ragionamento del caso e prova a ricostruire un passaggio. Indica quale spiegazione ti è servita o quale domanda rimane.",
    "question": "Prova il quesito e osserva il riscontro. Descrivi il tuo obiettivo, ciò che è successo e che cosa ti servirebbe per proseguire.",
    "experiment": "Fai una previsione, usa i comandi e confronta ciò che osservi. Registra se riesci a collegare il risultato alla spiegazione.",
    "bench": "Scegli un caso, modifica una grandezza e segui l'attività guidata. Annota che cosa riesci a mostrare e dove ti fermi.",
    "lab": "Scegli una domanda sul fenomeno e usa il laboratorio per esplorarla. Riferisci i passaggi provati e il risultato osservato.",
    "method": "Prova l'attività di formula o grafico, poi descrivi il ragionamento che i passaggi ti hanno permesso di ricostruire.",
}
COURSE_GOALS = {
    "C1": "Scegli una spiegazione di misure o moto, segui un esempio e prova a giustificare un passaggio. Puoi fermarti dopo un solo caso.",
    "C2": "Scegli un caso sui fluidi, fai una previsione e confrontala con una spiegazione o uno strumento. Descrivi il percorso che hai fatto.",
    "C3": "Scegli uno scambio di calore o una trasformazione del gas e ricostruisci che cosa accade nel caso proposto.",
    "C4": "Scegli un campo o un circuito e prova a collegare una figura, le parole e una relazione. Registra ciò che hai effettivamente usato.",
    "C5": "Scegli un caso su onde, luce o radiazioni e segui il ragionamento. Se apri un PDF, indica il documento e la pagina consultata.",
    "C6": "Scegli un breve allenamento o un raccordo fra argomenti, osserva il riscontro e prova a ritrovare il punto da riprendere.",
}


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def source(path: str) -> str:
    return SOURCE_PREFIX + path


def entry(key, title, description, goal, url, kind="route", availability="available", *,
          source_path="static/js/app.js", quick=False, course=None, **extra):
    item = {
        "id": key, "title": title, "description": description, "goal": goal,
        "url": url, "kind": kind, "availability": availability,
        "source": source(source_path), "quick": quick,
    }
    if course:
        item["courseId"] = course
    item.update(extra)
    return item


def native_items():
    """The same content/*.json set used by server.store.catalog_seed()."""
    courses = read_json(ROOT / "content/catalog.json")
    records = []
    by_id = {}
    for path in sorted((ROOT / "content").glob("*.json")):
        if path.name == "catalog.json":
            continue
        for record in read_json(path):
            key = record["id"]
            if key in by_id:
                raise ValueError(f"Native identifier duplicated: {key}")
            by_id[key] = record
            records.append((record, path.relative_to(ROOT).as_posix()))
    result = []
    for record, path in records:
        key, course, kind = record["id"], record["course"], record["kind"]
        extra = {"resourceId": key, "resourceVersion": record["version"],
                 "access": "course-entitlement", "courseIds": [course]}
        extra["courseIds"].extend(c["id"] for c in courses if course in c.get("includes", []))
        if kind in ("bench", "experiment"):
            url = f"/#banco/{key}"
        elif kind == "lab":
            url = f"/#lab/{key}/{course}"
        elif kind == "method":
            url = f"/#corso/{course}/metodo/{key}"
        else:
            url = f"/#materiale/{key}/{course}"
        goal = GOALS[kind]
        description = " · ".join(filter(None, (KINDS[kind], record.get("section"), record.get("skill"))))
        if record.get("exam"):
            # /#materiale/ID calls mode=practice, which excludes sealed exam
            # questions. Their actual accessible reader is the native folio.
            url = f"/download/{course}/simulazioni"
            extra.update(navigation="contained", containerId=f"download:{course}-simulazioni",
                         exam=record["exam"], position=record["order"],
                         practiceUrl=f"/#allenamento/{course}")
            description = f"Simulazione {record['exam']} · quesito {record['order']} · {key}. Consultabile nel fascicolo PDF; prova interattiva dall'allenamento C6."
            goal = f"Nel PDF trova la simulazione {record['exam']}, quesito {record['order']}. Conferma questo singolo quesito solo se lo hai osservato. Per svolgere la prova usa Allenamento C6."
        result.append(entry(f"native:{key}", record["title"], description, goal, url,
                            kind, source_path=path, course=course, quick=key in QUICK_NATIVE, **extra))
    return courses, records, result


def build_catalog():
    courses, native_source, native = native_items()
    corpus = read_json(ROOT / "preview/corpus/catalog.json")
    materials = read_json(ROOT / "preview/materiali/manifest.json")
    sections = []

    def section(key, title, description, items):
        sections.append({"id": key, "title": title, "description": description, "items": items})

    section("ingresso", "Orientarsi nella versione attuale",
            "Parti dalla tua prima impressione. Gli ingressi non attestano la revisione dei materiali che contengono.", [
        entry("route:home", "Il primo sguardo", "L'ingresso del prodotto nella candidata attuale.",
              "Apri CRIC per qualche minuto: che cosa pensi di poter fare, da dove inizieresti e quale informazione cercheresti?", "/#home", quick=True),
        entry("route:disciplines", "Percorsi e materie", "L'elenco dei percorsi attivi nell'installazione; questa mappa censisce il patrimonio di Fisica della candidata.",
              "Cerca un percorso adatto a un tuo obiettivo e spiega come lo hai scelto.", "/#discipline", source_path="multidiscipline/frontend.py"),
        entry("route:physics", "I sei corsi di Fisica", "L'ingresso ai cinque microcorsi e al percorso completo C6.",
              "Confronta due corsi e descrivi quale sceglieresti per un bisogno concreto.", "/#percorsi"),
        entry("route:sprint", "Esame rapido", "Indicazioni e accessi per preparare la prova partendo dalle attività.",
              "Cerca un punto di partenza compatibile con il tempo che hai oggi e motiva la scelta.", "/#sprint"),
        entry("route:sources", "Fonti e programma", "Le fonti e le dichiarazioni mostrate nel prodotto.",
              "Cerca il riferimento necessario per capire a quale programma si riferisce il percorso. Registra eventuali dubbi da verificare.", "/#fonti"),
    ])

    course_cards = []
    for course in courses:
        cid = course["id"]
        children = [r for r in native if r["courseId"] == cid]
        description = course["summary"]
        if course.get("includes"):
            description += (" L'elenco qui sotto contiene solo le risorse proprie di C6; i materiali C1–C5 sono riusati e censiti una sola volta. "
                            "Il filtro C6 può includere anche questi riusi. I 93 quesiti d'esame sono nei tre fascicoli, non nella pratica singola.")
        course_cards.append(entry(
            f"route:course-{cid}", f"{cid} · {course['title']}", description, COURSE_GOALS[cid],
            f"/#corso/{cid}", "course", source_path="content/catalog.json", quick=True, course=cid,
            children={"count": len(children), "items": children, "format": "cric-review-inline-v1",
                      "countUnit": "risorse proprie uniche", "includedCourseIds": course.get("includes", [])},
        ))
    section("corsi", "Tutti i materiali dei sei corsi",
            "Ogni lezione, esempio, quesito, attività di metodo, esperienza e banco ha un proprio riferimento. C6 riusa C1–C5 senza duplicare la copertura.", course_cards)

    tabs = [
        ("lezioni", "Lezioni", "Scegli una lezione e cerca ciò che ti serve per capire un passaggio."),
        ("esempi", "Esempi svolti", "Trova un esempio utile e segui la sua spiegazione."),
        ("esercizi", "Esercizi", "Trova un problema pertinente e controlla che cosa puoi fare dopo il tentativo."),
        ("metodo", "Formule inverse e grafici", "Trova il modo di esercitarti su una formula o un grafico."),
        ("attivita", "Verifiche e laboratori", "Scegli un'attività e leggi che cosa prevede prima di avviarla."),
        ("recupero", "Recupero", "Cerca come riprendere un passaggio a partire da un bisogno o da un errore."),
        ("pdf", "Fascicoli PDF", "Trova il fascicolo adatto e distingui il documento consultato dal resto del corso."),
    ]
    workflow_cards = []
    for cid in (c["id"] for c in courses):
        for tab, title, goal in tabs:
            workflow_cards.append(entry(f"route:{cid}-{tab}", f"{cid} · {title}",
                                        f"La sezione {title.lower()} del corso {cid}.", goal,
                                        f"/#corso/{cid}/{tab}", course=cid))
        workflow_cards.append(entry(f"route:{cid}-simulations", f"{cid} · Simulazioni per lezione",
                                    "Esperienze collegate alle lezioni, consultabili anche dall'indice generale.",
                                    "Trova un'esperienza adatta all'argomento e prova a tornare al materiale di partenza.",
                                    f"/#laboratori/{cid}", course=cid))
        workflow_cards.append(entry(f"route:{cid}-training", f"{cid} · Allenamento e prove",
                                    "Diagnosi, esercizi e verifiche disponibili nel corso." + (" Comprende i tre fascicoli di simulazione." if cid == "C6" else ""),
                                    "Scegli una modalità coerente con il tuo obiettivo, leggi le istruzioni e prova quanto riesci. Distingui le istruzioni viste dalla prova svolta.",
                                    f"/#allenamento/{cid}", source_path="static/js/practice.js", course=cid, access="course-entitlement"))
    section("flussi", "Le pagine e i percorsi di studio",
            "Puoi controllare anche la navigazione fra indice, lezioni, esercizi, recupero, verifiche e download. Le risorse contenute restano segnate singolarmente.", workflow_cards)

    resource_cards = [
        entry("route:resources", "Risorse per capire e spiegare", "Catalogo degli strumenti in uso libero, distinto dalle attività guidate.",
              "Parti da una domanda di studio o di tutoraggio, trova uno strumento e usalo per mostrare il caso.", "/#risorse", source_path="multidiscipline/static/js/risorse.js", quick=True),
        entry("route:simulations", "Tutte le esperienze di lezione", "Indice dei 181 esperimenti collegati alle lezioni, più i banchi e i laboratori.",
              "Cerca un fenomeno usando l'indice e prova il percorso verso una lezione o un banco.", "/#laboratori"),
    ]
    for record, path in native_source:
        if record["kind"] == "bench" or record["id"] == "SIM-C2-L004-03":
            key = record["id"]
            saveable = key in {"LAB3D-04", "SIM-C2-L004-03"}
            description = "Gli stessi modelli della candidata in uso libero."
            description += " Consente di conservare e riusare i parametri del caso." if saveable else " Il salvataggio dei casi non è attivo su questo strumento."
            resource_cards.append(entry(f"free:{key}", record["title"] + " · uso libero", description,
                                        "Scegli le condizioni di un caso, modifica un parametro e prova a spiegare ciò che cambia.",
                                        f"/#strumento/{key}", "free-tool", source_path="multidiscipline/static/js/risorse.js",
                                        course=record["course"], resourceId=key, access="course-entitlement"))
    resource_cards.extend([
        entry("route:collections", "Casi e raccolte personali", "Conserva i casi supportati e organizzali in una raccolta nel tuo quaderno.",
              "Salva un tuo caso, inseriscilo in una raccolta e prova a ritrovarlo. Indica che cosa è rimasto e che cosa non hai provato.",
              "/#raccolte", source_path="multidiscipline/static/js/risorse.js", access="personal-account"),
        entry("workflow:collection-sharing", "Condivisione e consegne di una raccolta", "Il percorso parte dalle tue raccolte. I collegamenti dei singoli casi e delle consegne vengono creati durante l'uso.",
              "Esplora i comandi di una tua raccolta e descrivi come useresti il caso in una spiegazione. Una schermata aperta non conferma che una consegna sia arrivata a un'altra persona.",
              "/#raccolte", "workflow", source_path="multidiscipline/static/js/consegna-raccolta.js",
              access="personal-account", navigation="workflow", countsAsResource=False),
    ])
    section("risorse", "Strumenti, casi e tutoraggio",
            "I dieci banchi e il galleggiamento possono essere aperti in uso libero. Salvataggio dei casi, raccolte e consegne hanno capacità e accessi distinti.", resource_cards)

    section("quaderno", "Accesso, ripresa e quaderno personale", "Il profilo della revisione e le tracce di studio sono scopi diversi: controlla entrambi quando provi a riprendere.", [
        entry("route:study", "Il mio studio", "Accesso e quaderno di studio della candidata; qui ritrovi le attività personali disponibili.",
              "Scegli qualcosa che vorresti ritrovare, cambia pagina e prova a riprendere. Indica quale traccia hai controllato.",
              "/#studio", source_path="static/js/account.js", quick=True),
        entry("route:error-diary", "Diario degli errori", "Il diario personale delle prove e dei recuperi effettivamente disponibili.",
              "Se hai un tentativo disponibile, segui un riscontro fino al materiale di recupero e cerca il modo di tornare al diario.",
              "/#studio/diario", source_path="static/js/app.js", access="personal-account"),
        entry("route:login", "Accesso al quaderno", "L'ingresso all'account di studio della candidata.",
              "Controlla se capisci con quale identità stai lavorando e come tornare al punto da cui eri partito.",
              "/#accedi/entra", source_path="static/js/account.js"),
    ])

    downloads = []
    labels = {"dispensa": "Dispensa", "esercizi": "Esercizi con soluzioni", "simulazioni": "Tre simulazioni di Fisica"}
    for course in courses:
        cid = course["id"]
        for book in (["dispensa", "esercizi", "simulazioni"] if cid == "C6" else ["dispensa", "esercizi"]):
            downloads.append(entry(f"download:{cid}-{book}", f"{cid} · {labels[book]}",
                                   "Fascicolo nativo del corso; la consegna dipende dall'accesso al corso.",
                                   "Apri il documento e annota titolo, pagina e passaggio consultato. Conferma la lettura solo dopo aver visto il PDF.",
                                   f"/download/{cid}/{book}", "pdf", source_path="server/printing.py", course=cid,
                                   access="course-entitlement", navigation="download", quick=cid == "C5" and book == "dispensa"))
    section("pdf", "Tutti i fascicoli nativi", "Tredici download distinti. Aprire il collegamento non prova che il documento sia stato scaricato o letto.", downloads)

    section("r12", "Le alternative di lettura R1.2", "Due proposte funzionanti sullo stesso caso di galleggiamento, con stato editoriale distinto dalla versione attuale.", [
        entry("draft:r12-racconto", "R1.2 · Racconto continuo", "Testo, passaggi e rappresentazioni seguono la lettura. È una proposta da valutare.",
              "Ricostruisci perché il corpo galleggia e quale parte resta immersa. Annota ciò che usi e ciò che ti manca, poi confronta l'altra struttura se vuoi.",
              "/revisione/index.html?vista=racconto", "prototype", "draft", source_path="preview/revisione/index.html", course="C2", quick=True),
        entry("draft:r12-affiancata", "R1.2 · Spiegazione affiancata", "Su schermi ampi una rappresentazione accompagna il testo. È una proposta da valutare.",
              "Segui lo stesso obiettivo dell'altra lettura. Scrivi quale hai visto per prima e quale differenza osservabile incide sul tuo uso.",
              "/revisione/index.html?vista=affiancata", "prototype", "draft", source_path="preview/revisione/index.html", course="C2", quick=True),
        entry("draft:r12-widths", "R1.2 · Confronto delle larghezze", "Una finestra di confronto per la disposizione del contenuto. Ridurre la finestra non equivale a provare un telefono reale.",
              "Controlla un passaggio a più larghezze e, se possibile, ripetilo su un dispositivo reale. Specifica il tipo di prova.",
              "/revisione/review.html", "prototype", "draft", source_path="preview/revisione/review.html", course="C2"),
    ])

    recovered = []
    for material in materials["entries"]:
        description = material["description"] + " " + material["status_label"] + "."
        # Keep relevant operational boundaries visible, without priming the
        # reviewer with the old dossier's list of particular defects.
        if material["id"] == "DOTS-C5-BOOK-20261207":
            description += " 25 pagine; distinto dal fascicolo nativo. I rimandi interni possono aprire l'ambiente precedente."
        elif material["kind"] == "html_prototype":
            description += " Prototipo separato, non registra tentativi nel quaderno nativo."
        elif material["kind"] == "html_document":
            description += " Testo consultabile, senza salvataggio di progresso nel corso."
        recovered.append(entry("recovered:" + material["id"], material["title"], description,
                               "Leggi o prova un passaggio concreto. Riferisci a quale documento e versione ti riferisci, che cosa funziona e quale cambiamento motivato proponi.",
                               "/materiali-revisione/" + material["path"], material["kind"], "draft",
                               source_path="preview/materiali/manifest.json", course=material["course"],
                               navigation="download" if material["kind"] == "pdf" else "direct"))
    section("recuperati", "Materiali recuperati e prototipi", "Quattro materiali distinti, consultabili per la revisione; la presenza non ne attesta l'adozione nel corso nativo.", recovered)

    counts = corpus["counts"]
    quick_corpus = next(r for r in corpus["records"] if r["id"] == "AR-u1-area-conversion-01")
    section("corpus", "L'intero archivio editoriale", "Ogni record è cercabile per titolo o identificatore e apribile nella banca con provenienza e stato DRAFT.", [
        entry("corpus:" + quick_corpus["id"], quick_corpus["title"],
              "Un quesito del patrimonio editoriale DRAFT. Il suo stato resta distinto dall'edizione nativa del corso.",
              "Segui un solo quesito della banca e commenta un passaggio preciso. Puoi poi cercare un altro argomento nell'indice completo.",
              f"/corpus-revisione/?course={quick_corpus['course']}&id={quick_corpus['id']}", quick_corpus["kind"], "draft",
              source_path="preview/corpus/catalog.json", course=quick_corpus["course"], quick=True,
              parentId="corpus:all", resourceId=quick_corpus["id"]),
        entry("corpus:all", "Quesiti e attività in lavorazione",
              f"{len(corpus['records'])} record: {counts['sourceQuestions'] + counts['supplementalQuestions']} quesiti e {counts['activities']} attività. Bozze consultabili; non equivalgono a prove autonome approvate.",
              "Cerca un argomento o un identificatore, apri un record e commenta un passaggio preciso. L'apertura della banca non segna come viste tutte le sue voci.",
              "/corpus-revisione/", "dataset", "draft", source_path="preview/corpus/catalog.json",
              children={"count": len(corpus["records"]), "sourceUrl": "/corpus-revisione/catalog.json",
                        "format": "cric-corpus-index-v1", "recordsPath": "records", "idPrefix": "corpus:",
                        "urlTemplate": "/corpus-revisione/?course={course}&id={id}",
                        "countUnit": "record editoriali DRAFT unici", "availability": "draft",
                        "fields": {"id": "id", "title": "title", "courseId": "course", "kind": "kind", "skill": "skill"}}),
    ])

    section("idee", "Direzione del progetto e idee da discutere", "Leggi questa parte dopo il primo sguardo. Sono ipotesi e bisogni da discutere; non nuove funzioni già disponibili.", [
        entry("idea:continuity", "Collegare studio, tutor, lavagna e quaderno",
              "Direzione proposta: riusare casi e materiali tra CRIC, Ardesia, lavagna e quaderno conservando il contesto. Le raccolte attuali sono una parte del percorso, non l'intera integrazione.",
              "Descrivi una situazione reale, ciò che fai oggi e il passaggio che vorresti migliorare. Quale piccola prova renderebbe valutabile l'idea?",
              "/daiana/guida-rapida.html#idee", "idea", "idea", source_path="preview/daiana/quaderno-precedente.html", navigation="reference", countsAsResource=False, quick=True),
        entry("idea:stem-tools", "Kirchhoff, Numeria e altri strumenti STEM",
              "Sviluppi citati nella visione del progetto, da valutare per utilità e manutenzione. Questa candidata non li presenta come funzioni provabili.",
              "Quale bisogno concreto merita una prova? Indica il destinatario, il risultato desiderato e che cosa dovrebbe restare semplice.",
              "/daiana/guida-rapida.html#idee", "idea", "idea", source_path="preview/daiana/quaderno-precedente.html", navigation="reference", countsAsResource=False),
        entry("idea:reusable-teaching", "Materiali riutilizzabili e nuove prove didattiche",
              "Direzione proposta: trasformare esperienze di tutoraggio in materiali riutilizzabili, verificando valore e comprensibilità con le persone che li useranno.",
              "Proponi un solo caso da costruire o migliorare, spiega perché servirebbe e quale risultato osservabile cercheresti.",
              "/daiana/guida-rapida.html#idee", "idea", "idea", source_path="preview/daiana/quaderno-precedente.html", navigation="reference", countsAsResource=False),
        entry("scope:author", "Aree riservate all'autore", "Il prodotto comprende strumenti di redazione, edizioni e gestione riservata. Il profilo di revisione non apre dati personali di altre persone né funzioni di pubblicazione.",
              "Se il tuo feedback riguarda un flusso di redazione, descrivi il bisogno. La sua prova richiede un contesto autorizzato distinto.",
              "/daiana/guida-rapida.html#aree-riservate", "scope", "available", source_path="static/js/editor.js",
              access="author-only", navigation="reference", countsAsResource=False),
    ])

    source_paths = sorted((ROOT / "content").glob("*.json")) + [
        ROOT / "preview/corpus/catalog.json", ROOT / "preview/materiali/manifest.json",
        ROOT / "static/js/app.js", ROOT / "static/js/practice.js", ROOT / "static/js/attivita-metodo.js",
        ROOT / "server/store.py", ROOT / "server/application/study.py", ROOT / "multidiscipline/frontend.py",
        ROOT / "multidiscipline/static/js/risorse.js", ROOT / "preview/revisione/index.html",
    ]
    sources = [{"path": source(p.relative_to(ROOT).as_posix()), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in source_paths]
    source_fingerprint = hashlib.sha256(json.dumps(sources, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    all_cards = [item for section in sections for item in section["items"]]
    return {
        "schema": SCHEMA, "version": VERSION, "title": "Tutta la candidata, una risorsa alla volta",
        "sourceFingerprint": source_fingerprint, "sources": sources,
        "scope": "Inventario della candidata corrente: patrimonio nativo caricato da catalog_seed, interfacce raggiungibili, materiali di revisione e indice editoriale DRAFT. Gli accessi personali restano quelli del prodotto.",
        "availabilityLabels": {"available": "Presente nella candidata", "draft": "Bozza o prototipo consultabile", "idea": "Idea da discutere"},
        "counts": {"nativeCourses": len(courses), "nativeResourcesUnique": len(native),
                   "nativeKinds": dict(sorted(Counter(r["kind"] for r in native).items())),
                   "nativeCourseOwnResources": {c["id"]: sum(r["courseId"] == c["id"] for r in native) for c in courses},
                   "nativeCourseVisibleItems": {c["id"]: sum(c["id"] in r["courseIds"] and "exam" not in r for r in native) for c in courses},
                   "nativeExamQuestions": sum("exam" in r for r in native), "nativeDownloads": len(downloads),
                   "freeTools": sum(r["kind"] == "free-tool" for r in resource_cards),
                   "editorialDraftRecords": len(corpus["records"]), "recoveredMaterials": len(recovered),
                   "mapCards": len(all_cards)},
        "coverageRules": [
            "Aprire una pagina non significa averla guardata, provata o conclusa: servono dichiarazioni distinte della persona.",
            "Aprire un corso, una raccolta, un PDF o la banca non completa i record che contiene.",
            "I materiali riusati in C6 conservano lo stesso identificatore; non sono nuove risorse.",
            "I 93 quesiti dei fascicoli si consultano nel PDF o nella simulazione. La richiesta di download non conferma la lettura del singolo quesito.",
            "Idee, capacità riservate e pagine contenitore restano separate dal conteggio delle risorse effettivamente provate.",
            "Un blocco di accesso, un campo vuoto e una parte non provata non equivalgono a una valutazione positiva o negativa.",
            "Il catalogo descrive risorse e accessi della candidata; non certifica approvazione scientifica, efficacia didattica o revisione umana.",
        ],
        "sections": sections,
    }


def inline(text):
    text = escape(text)
    text = re.sub(r"\[([^]]+)\]\(([^ )]+)\)", r'<a href="\2">\1</a>', text)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)


def guide_html(markdown):
    """Render the intentionally small Markdown subset used in the guide."""
    blocks, paragraph, list_kind, table_rows = [], [], None, []

    def flush_paragraph():
        if paragraph:
            blocks.append("<p>" + inline(" ".join(paragraph)) + "</p>")
            paragraph.clear()

    def close_list():
        nonlocal list_kind
        if list_kind:
            blocks.append(f"</{list_kind}>")
            list_kind = None

    def close_table():
        if not table_rows:
            return
        head, *body = table_rows
        blocks.append('<div class="table-wrap"><table><thead><tr>' + "".join('<th scope="col">' + inline(c) + '</th>' for c in head) + '</tr></thead><tbody>')
        for row in body:
            blocks.append("<tr>" + "".join("<td>" + inline(c) + "</td>" for c in row) + "</tr>")
        blocks.append("</tbody></table></div>")
        table_rows.clear()

    for line in markdown.splitlines() + [""]:
        if line.startswith("|"):
            flush_paragraph(); close_list()
            cells = [c.strip() for c in line.strip("|").split("|")]
            if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                table_rows.append(cells)
            continue
        close_table()
        if not line.strip():
            flush_paragraph(); close_list()
        elif match := re.match(r"^(#{1,3}) (.+?)(?: \{#([a-z0-9-]+)\})?$", line):
            flush_paragraph(); close_list()
            level, title, key = len(match[1]), match[2], match[3]
            anchor = f' id="{key}"' if key else ""
            blocks.append(f"<h{level}{anchor}>" + inline(title) + f"</h{level}>")
        elif match := re.match(r"^(?:([-*]) |(\d+)\. )(.+)$", line):
            flush_paragraph()
            desired = "ul" if match[1] else "ol"
            if desired != list_kind:
                close_list(); blocks.append(f"<{desired}>"); list_kind = desired
            blocks.append("<li>" + inline(match[3]) + "</li>")
        else:
            close_list(); paragraph.append(line.strip())
    style = """
:root{color-scheme:light;--ink:#233d36;--muted:#52645d;--paper:#faf8f2;--line:#d7ded6;--accent:#17694f}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:17px/1.65 ui-sans-serif,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
a{color:var(--accent);text-underline-offset:.18em;overflow-wrap:anywhere}.guide-bar{max-width:900px;padding:20px 28px;margin:auto;display:flex;flex-wrap:wrap;gap:12px 24px;border-bottom:1px solid var(--line);font-size:.9rem}
main{max-width:900px;margin:auto;padding:28px 28px 64px}h1,h2,h3{line-height:1.2;text-wrap:balance}h1{font-family:Georgia,"Times New Roman",serif;font-weight:500;font-size:clamp(2.3rem,5vw,3.8rem)}h2{font-size:1.55rem;margin:2em 0 .7em;padding-top:.7em;border-top:1px solid var(--line)}h3{font-size:1.2rem;margin:1.5em 0 .6em}p{margin:.85em 0}li{margin:.6em 0}ul,ol{padding-left:1.5em}.table-wrap{overflow-x:auto;margin:1.4em 0;border:1px solid var(--line);border-radius:8px}table{border-collapse:collapse;width:100%;font-size:.92em;line-height:1.5}th,td{text-align:left;vertical-align:top;padding:12px;border-bottom:1px solid var(--line)}th{background:#e9eee5}tr:last-child td{border-bottom:0}.skip{position:absolute;left:12px;top:-80px}.skip:focus{top:8px;background:white;padding:8px;z-index:2}a:focus-visible{outline:3px solid var(--accent);outline-offset:3px}footer{max-width:844px;margin:auto;padding:20px 0 42px;border-top:1px solid var(--line);color:var(--muted);font-size:.85rem}
@media(max-width:560px){body{font-size:16px}main{padding:24px 20px 44px}.guide-bar{padding:18px 20px}h2{font-size:1.35rem}th,td{padding:10px}footer{margin:0 20px}}@media print{body{background:white;color:#15271f;font-size:10.5pt;line-height:1.5}.guide-bar,.skip{display:none}main{max-width:none;padding:0}h1{font-size:30pt}h2,h3{break-after:avoid}.table-wrap{overflow:visible}tr,li{break-inside:avoid}a{color:inherit}thead{display:table-header-group}}
"""
    return ('<!doctype html>\n<html lang="it">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<meta name="robots" content="noindex,nofollow">\n'
            '<meta name="theme-color" content="#faf8f2">\n'
            '<title>La tua revisione, passo per passo · CRIC</title>\n'
            '<meta name="description" content="Guida rapida: identità, tutto il materiale, critica utile, avanzamento, dispositivi e consegna.">\n'
            '<style>' + style + '</style>\n</head>\n<body>\n'
            '<a class="skip" href="#guida">Vai alla guida</a>\n'
            '<nav class="guide-bar" aria-label="Strumenti della revisione"><a href="/daiana/">Apri la revisione</a>'
            '<a href="#iniziare">Primi passi</a><a href="#feedback">Feedback utile</a><a href="#riprendere">Ripresa e dispositivi</a>'
            '<a href="#idee">Idee e futuro</a></nav>\n<main id="guida">\n' + "\n".join(blocks) +
            '\n</main>\n<footer>CRIC · Guida della candidata di revisione · 7 dicembre 2026. '
            'Puoi stampare questa pagina dal browser. <a href="/daiana/">Torna alla revisione</a>.</footer>\n</body>\n</html>\n')


def generated_files():
    catalog = json.dumps(build_catalog(), ensure_ascii=False, separators=(",", ":")) + "\n"
    return {OUTPUT: catalog, GUIDE_HTML: guide_html(GUIDE_MD.read_text(encoding="utf-8"))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if generated files differ; do not write.")
    args = parser.parse_args()
    stale = []
    for path, body in generated_files().items():
        if args.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != body:
                stale.append(path.relative_to(ROOT).as_posix())
        else:
            path.write_text(body, encoding="utf-8")
            print(f"Generated {path.relative_to(ROOT)} ({len(body.encode('utf-8'))} bytes)")
    if stale:
        raise SystemExit("Regenerate the review catalog/guide: " + ", ".join(stale))
    if args.check:
        print("Review catalog and guide match the current source inventory.")


if __name__ == "__main__":
    main()
