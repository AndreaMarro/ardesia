"""Verifica in un tree Git gli ingressi CRIC, i riferimenti locali e la copertura del mandato."""
import argparse
from collections import Counter
from functools import lru_cache
import gzip
import hashlib
import io
import json
from pathlib import Path
import posixpath
import re
import struct
import subprocess
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--ref", default="HEAD", help="Commit o tree del ramo documentale")
args = parser.parse_args()
here = Path(__file__).resolve().parent


def git(*command):
    return subprocess.check_output(["git", "-C", str(here), *command])


root = Path(git("rev-parse", "--show-toplevel").decode().strip())
dossier = here.relative_to(root).as_posix()
docs = posixpath.dirname(posixpath.dirname(dossier))
files = set(git("ls-tree", "-r", "--full-tree", "--name-only", "-z", args.ref).decode().split("\0"))
directories = set(git("ls-tree", "-r", "-d", "--full-tree", "--name-only", "-z", args.ref).decode().split("\0"))


@lru_cache(maxsize=None)
def contents(path):
    return git("show", args.ref + ":" + path)


def page(path):
    return contents(path).decode()


def section(text, heading):
    marker = re.search(r"^## " + re.escape(heading) + r"$", text, re.M)
    if not marker:
        raise ValueError(f"Sezione mancante: {heading}")
    return text[marker.end():].split("\n## ", 1)[0]


def check(value, error):
    if not value:
        raise ValueError(error)


def table_rows(text):
    for line in text.splitlines():
        if line.startswith("|") and line.endswith("|"):
            yield [cell.strip() for cell in re.split(r"(?<!\\)\|", line[1:-1])]


def artifact(directory, relative):
    check(relative and not posixpath.isabs(relative) and posixpath.normpath(relative) == relative
          and relative != ".." and not relative.startswith("../"), f"Percorso di prova non relativo: {relative}")
    path = posixpath.join(directory, relative)
    check(path in files, f"Artefatto mancante nel tree: {path}")
    return contents(path)


def verify_science_archive(directory, baseline):
    run = baseline["corpus"]["coesistenzaRipetutaSulRegistroScientificoCorrente"]
    archive = run["archivio"]
    data = artifact(directory, archive["file"])
    check(len(data) == archive["bytes"] and hashlib.sha256(data).hexdigest() == archive["sha256"],
          "Impronta o dimensione dell’archivio di coesistenza errata")
    raw = gzip.decompress(data)
    check(len(raw) == run["bytesOutputIntegrale"] and hashlib.sha256(raw).hexdigest() == run["sha256OutputIntegrale"],
          "L’output di coesistenza decompresso differisce dalla ricevuta")
    replay = json.loads(raw)
    repeat = run["ripetizione"]
    check(replay["registryFileSha256"] == run["sha256Registry"]
          and all(replay[key] == expected for key, expected in run["verifiche"].items())
          and (replay["firstImportSaved"], replay["repeatedImportSaved"], replay["repeatedImportUnchanged"])
          == (repeat["primaImportazione"], repeat["secondaImportazione"], repeat["bozzeInvariateAlSecondoPassaggio"]),
          "I risultati dichiarati nella baseline differiscono dal replay scientifico")


def verify_screenshots(folder, shots):
    check(shots, f"Ricevuta priva di schermate in {folder}")
    names = set()
    for shot in shots:
        name = shot["file"]
        data = artifact(folder, name)
        check(name not in names and hashlib.sha256(data).hexdigest() == shot["sha256"],
              f"Schermata duplicata o impronta errata: {folder}/{name}")
        check(len(data) >= 24 and data.startswith(b"\x89PNG\r\n\x1a\n") and data[12:16] == b"IHDR"
              and struct.unpack(">II", data[16:24]) == (shot["width"], shot["height"]),
              f"Dimensioni o intestazione PNG discordanti: {folder}/{name}")
        names.add(name)
    archived = {posixpath.relpath(path, folder) for path in files if path.startswith(folder + "/") and path.endswith(".png")}
    check(names == archived, f"Le schermate archiviate e quelle registrate differiscono in {folder}")
    return len(names)


receipt = json.loads(contents(dossier + "/consegna-github.json"))
source = receipt["mandate"]
mandate = contents(source["path"])
check(len(mandate) == source["bytes"] and hashlib.sha256(mandate).hexdigest() == source["sha256"],
      "I byte del mandato differiscono dalla ricevuta della consegna")
chapters = re.findall(r"^## (\d+)\. ", mandate.decode(), re.M)
check(chapters == list(map(str, range(1, source["sections"] + 1))), "Numerazione delle sezioni del mandato")

def verify_research(directory):
    def evidence(relative):
        return json.loads(artifact(directory, relative))

    reader = evidence("didattica/ricevuta-lettore.json")
    comparisons = reader["cases"]
    check(len(comparisons) == 12 and {case["variant"] for case in comparisons} == {"A", "B", "C"},
          "Confronto delle alternative del lettore incompleto")
    check(len(reader["controesempiC"]) == 3 and len(reader["esercitazione"]) == 4,
          "Controprove di rientro, autonomia o esame mancanti")
    local = evidence("tecnologia/benchmark-finale.json")
    receipt = evidence("review/ricevuta-review-benchmark.json")
    check(hashlib.sha256(artifact(directory, "tecnologia/benchmark-finale.json")).hexdigest() == receipt["ricevutaSHA256"],
          "La review del benchmark non si riferisce ai risultati archiviati")
    check(local["prodotto"] == reader["product"] == evidence("tecnologia/mcp-c2.json")["head"],
          "Le prove F2 si riferiscono a versioni diverse del prodotto")
    check(len(local["prove"]) == receipt["risposteRilette"] == 36 and len({row["caso"] for row in local["prove"]}) == 9,
          "Casi di inferenza locale o revisione incompleti")
    inventory = evidence("patrimonio/inventario.json")
    readings = inventory["lettureGit"]
    counts = inventory["perimetroAl3Dicembre2026"]
    check(len({(r["repo"], r["path"]) for r in readings}) == counts["percorsiVerificati"] == 42
          and len({r["blob"] for r in readings}) == counts["blobGitDistinti"] == 41
          and len({r["repo"] for r in readings}) == counts["conFilePertinentiLetti"] == 21,
          "Provenienza delle letture interprogetto incoerente")
    check(sum(counts[key] for key in ("conFilePertinentiLetti", "solaRicognizioneRadice", "senzaCommitHTTP409"))
          == counts["repositoryAccessibili"], "Copertura delle radici incoerente")
    variants = evidence("tutor/materiali/esiti/ricevuta-confronto.json")
    for item in variants["file"]:
        data = artifact(directory + "/tutor/materiali/esiti", item["nome"])
        check(len(data) == item["bytes"] and hashlib.sha256(data).hexdigest() == item["sha256"],
              f"Impronta del confronto visivo diversa: {item['nome']}")
    check(len(variants["compiti"]) == 3 and len(variants["layout"]) == 9 and not variants["errori"],
          "Tre direzioni visive incomplete")
    replay_path = "review/canone-integrato.json"
    archive_path = "review/ripetizione-canone.zip"
    replay_files = {replay_path, archive_path}
    summary = page(directory + "/README.md")
    linked = {name for name in replay_files if f"]({name})" in summary}
    archived = {name for name in replay_files if directory + "/" + name in files}
    check(linked == archived and (not archived or archived == replay_files),
          "Rinvii, ricevuta e archivio del replay sul canone non corrispondono")
    if archived:
        replay = evidence(replay_path)
        check(re.fullmatch(r"[0-9a-f]{40}", replay["canoneProdotto"])
              and replay["canoneProdotto"] == replay["mcp"]["head"],
              "Ref della prova finale di prodotto assente o diversa dal client MCP")
        check(len(replay["lezione"]["passi"]) == 15 and not replay["lezione"]["erroriPagina"]
              and replay["didattica"]["casi"] == len(comparisons) and replay["didattica"]["controproveTotali"] == 7
              and len(replay["sha256ASTIdentici"]) == 2
              and replay["profiloScientifico"] == evidence("review/impronta-rinvii.json")["profiloDopoLoSpostamento"],
              "Riesecuzione sul prodotto integrato incompleta")
        with ZipFile(io.BytesIO(artifact(directory, archive_path))) as archive:
            digests = dict(replay["impronteRicevuteIntegrali"])
            lesson = json.loads(archive.read("lezione/ricevuta.json"))
            check(lesson["product"]["sha"] == replay["canoneProdotto"] and len(lesson["screenshots"]) == 4,
                  "La ripetizione del primo incontro non corrisponde al canone")
            for capture in lesson["screenshots"]:
                digests["lezione/" + capture["file"]] = capture["sha256"]
            check(len(digests) == 7 and sorted(archive.namelist()) == sorted(digests),
                  "Ricevute o schermate mancanti nell’archivio della ripetizione")
            for name, digest in digests.items():
                check(hashlib.sha256(archive.read(name)).hexdigest() == digest,
                      f"Impronta errata nella ripetizione sul canone: {name}")
    for name in ("tecnologia", "didattica", "design", "patrimonio"):
        artifact(directory, "review/" + name + ".md")


def verify_didactics(directory):
    def evidence(name):
        return json.loads(artifact(directory, name))

    baseline = evidence("regia/ingressi.json")
    product = baseline["remote"]["officina-di-fisica"]
    science = evidence("scienza/prove/ricevuta-editoriale.json")
    oracle = evidence("review/oracolo.json")
    comparison = evidence("review/controprova-proposte.json")
    diary = evidence("diario/ricevuta-diario.json")
    inventory = evidence("regia/copertura.json")
    check(product == science["prodotto"] == diary["prodotto"] == inventory["product"]
          == oracle["sha_riscontro_byte_per_byte"], "I controlli di partenza F3 devono riferirsi allo stesso prodotto")
    ids = {"C2-E007", "C3-E003", "C2-Q071"}
    rubric = artifact(directory, "scienza/valutazione.md").decode()
    for item in ids:
        chapter = re.search(r"^### " + item + r" · .*?$(.*?)(?=^#{2,3} |\Z)", rubric, re.S | re.M)
        check(chapter and re.findall(r"^\| (\d+) · ", chapter[1], re.M) == list("123456789"),
              f"Rubrica F3 incompleta per {item}")
    check(science["ruoli"]["lettoreAccedeAEditor"] == 403 and not science["erroriBrowser"]
          and not science["richiesteEsterne"], "Diritti, esecuzione o isolamento delle prove editoriali F3")
    initial, final = science["prima"], science["dopoTutteLeProve"]
    check(final["numeroLive"] == initial["numeroLive"] == 991 and initial["improntaCatalogoLive"] == final["improntaCatalogoLive"]
          and all(final["head"][item] == {"live": 1, "draft": 2} for item in ids), "Le bozze devono preservare il catalogo live")
    check({(x["id"], x["browser"], x["revisione"]) for x in science["lettore"]}
          == {(item, engine, 1) for item in ids for engine in ("Chromium", "WebKit")}, "Letture F3 v1 incomplete")
    check({(x["id"], x["browser"], x["revisioneAnteprima"]) for x in science["editor"]}
          == {(item, engine, 2) for item in ids for engine in ("Chromium", "WebKit")}, "Anteprime F3 v2 incomplete")
    for x in science["editor"]:
        check(x["misure"]["viewport"] == x["misure"]["larghezzaPagina"] == 320, "Larghezza dell’anteprima F3")
        if x["id"] in {"C2-E007", "C3-E003"}:
            check(x["misure"]["tabelleMathML"] and all(step["inViewport"] for step in x["libertaTutor"]["ordine"]),
                  "Tabella o scelta dei percorsi mancante")
    check({(x["id"], x["revisione"]) for x in science["carta"]} == {(i,v) for i in ids for v in (1,2)}
          and all(x["paroleFuoriPagina"] == 0 and x["pagine"] > 0 for x in science["carta"]), "Estratti A4 F3 incompleti")
    for name, digest in science["sha256File"].items():
        raw = artifact(directory + "/scienza/prove", name)
        check(hashlib.sha256(raw).hexdigest() == digest and raw.startswith(b"%PDF" if name.endswith(".pdf") else b"\x89PNG"),
              f"Artefatto editoriale diverso dalla ricevuta: {name}")
    for filename, digest in comparison["sha256_lotti"].items():
        package = (artifact(dossier, filename) if filename == "C2-Q071-per-revisione.astra.json"
                   else artifact(directory + "/scienza", filename))
        check(hashlib.sha256(package).hexdigest() == digest, f"Il lotto {filename} differisce dalla controprova")
    arch = oracle["archimede"]
    check([(x["immerso_cm3"], x["emerso_cm3"]) for x in arch["casi"] if x["rho_kg_m3"] in (800,900)]
          == [(360,90), (405,45)] and arch["incremento_punti_percentuali"] == 10, "Bilancio del galleggiamento")
    check([x["V_L"] for x in oracle["gas"]["isoterma"]] == [0.49884,0.24942]
          and any(x["T_K"] == 360 and x["V_L"] == 0.598608 for x in oracle["gas"]["isobara"]), "Dati dei gas")
    check(oracle["poiseuille"]["rapporto_pressioni_a_Q_costante"] == "81/16", "Rapporto Q071")
    check(inventory["courses"]["C6"]["ownOrdinaryQuestions"] == 13 and
          sum(v["ownOrdinaryQuestions"] for v in inventory["courses"].values()) == 513, "Copertura per corso F3")
    check(diary["identitaDistinte"] == len(diary["profili"]) == 16 and len(diary["ritorni"]) == 6 and
          {r["contenitore"] for r in diary["ritorni"]} == {f"C{i}" for i in range(1,7)}, "Rientri e profili indipendenti")
    exams = diary["confini"]["treSimulazioni"]
    check([e["fascicolo"] for e in exams] == [1,2,3] and all(e["schermateQuesitoVisitate"] == 31
          and not e["chiaviSoluzioniEsitiInAnteprima"] and e["azioneInCorso"] == {"hint":400, "reveal":400}
          for e in exams) and diary["confini"]["esame"]["dopoConsegnaERicarica"]["chiaviSoluzioniDisponibiliInRunPersonale"] == 31,
          "Accesso a chiavi/soluzioni prima e dopo la consegna")
    for name, shot in diary["schermate"].items():
        check(hashlib.sha256(artifact(directory + "/diario", name)).hexdigest() == shot["sha256"],
              f"Cattura diario diversa: {name}")
    units = evidence("review/verifica-banco.json")
    check(units["esperimenti"] == 181 and units["letture_ai_riferimenti"] == 362 and len(units["differenze_con_nuova_unita"]) == 8,
          "Controprova della composizione del banco")
    for run_folder, unit in (("base", "%"), ("candidata", "punti percentuali")):
        run = evidence("regia/" + run_folder + "/ricevuta.json")
        check(len(run["figure"]) == 4 and len(run["prove"]) == 8 and
              len(run["lettore"]) == 2 and [(r["percentage"], r["difference"], r["differenceUnit"]) for r in run["banco"]]
              == [(80,55,unit), (90,65,unit)], f"Banco, prove o figure {run_folder}")
        if directory + "/regia/scala-invertita.svg" in files:
            extra = run["variantiDiScala"]
            scale_oracle = evidence("review/scale-aggiuntive.json")
            check(extra["displacement"] == scale_oracle["C1_stimolo_sintetico"]["spostamento_m"] == -2
                  and extra["distance"] == scale_oracle["C1_stimolo_sintetico"]["cammino_m"] == 14
                  and extra["periodSeconds"] == scale_oracle["C5-Q002_v1"]["periodo_s"] == 0.15
                  and [(i["id"], i["revision"]) for i in extra["ordinary"]] == [("C1-Q023",2), ("C5-Q002",1)]
                  and all(i["correct"] and not i["aided"] for i in extra["ordinary"]), "Varianti di scala per C1 e C5")
        verify_screenshots(directory + "/regia/" + run_folder, run["screenshots"])
        check(run["product"] == (product if run_folder == "base" else units["sha_prodotto"]),
              "La prova del banco e la verifica indipendente si riferiscono a versioni diverse")
    support = evidence("review/supporti.json")
    check(support["letture_rieseguite"] == support["anteprime_confrontate"] == 6 and
          support["png_identici_al_byte"] == 8 and support["pagine_PDF_identiche_testo_e_pixel_72dpi"] == 11,
          "Controprova indipendente delle anteprime e degli estratti A4")
    artifact(directory + "/review", "revisione.md")
    integrated_name = "regia/canone-integrato.json"
    if directory + "/" + integrated_name in files:
        integrated = evidence(integrated_name)
        check(re.fullmatch(r"[a-f0-9]{40}", integrated["product"]) and
              integrated["headProvata"] == units["sha_prodotto"] and integrated["numeroLive"] == 991 and
              integrated["publicBefore"]["mode"] == integrated["publicAfter"]["mode"] == "verifica",
              "Identità o perimetro del prodotto integrato")
        bundle = integrated["archivio"]
        raw = artifact(directory + "/regia", bundle["file"])
        check(hashlib.sha256(raw).hexdigest() == bundle["sha256"], "Impronta del replay integrato")
        with ZipFile(io.BytesIO(raw)) as archive:
            hashes = bundle["sha256File"]
            check(len(archive.namelist()) == len(hashes) and set(archive.namelist()) == set(hashes),
                  "Artefatti mancanti o duplicati nel replay F3")
            for name, digest in hashes.items():
                check(hashlib.sha256(archive.read(name)).hexdigest() == digest, f"Replay F3 modificato: {name}")
            bench = json.loads(archive.read("banco/ricevuta.json"))
            book = json.loads(archive.read("diario/ricevuta-diario.json"))
            volume = json.loads(archive.read("edizioni/ricevuta-editoriale.json"))
            lesson = json.loads(archive.read("lezione/ricevuta.json"))
            check(integrated["product"] == bench["product"] == book["prodotto"] == volume["prodotto"] == lesson["product"]["sha"]
                  and integrated["passiLezioneF1"] == len(lesson["steps"]) == 15
                  and integrated["figureMisurate"] == len(bench["figure"]) == 4
                  and integrated["proveOrdinarie"] == len(bench["prove"]) == 8
                  and integrated["identitaDiario"] == book["identitaDistinte"] == 16
                  and integrated["schermateSigillate"] == sum(x["schermateQuesitoVisitate"] for x in book["confini"]["treSimulazioni"]) == 93
                  and len(volume["carta"]) == 6, "Percorso rieseguito sul prodotto integrato incompleto")
            gate = evidence("regia/controlli-pr.json").get("controlloDelRitmo")
            if gate:
                replay = json.loads(archive.read(gate["percorsoNelPacchetto"]))
                groups = {"C2-E007": [[1, 2, 3], [4, 5]], "C3-E003": [[1, 2], [3, 4]]}
                readings = [row for row in replay["lettore"] if row["id"] in groups]
                check(replay["prodotto"] == integrated["product"] and len(readings) == 4 and len(replay["carta"]) == 6
                      and {(row["id"], row["browser"]) for row in readings} == {(i, b) for i in groups for b in ("WebKit", "Chromium")}
                      and all(row["progressione"]["gruppiDaTastiera"] == groups[row["id"]] and
                              row["progressione"]["confermeCore"] == [{"pace": "steps", "http": 200}, {"pace": "continuous", "http": 200}]
                              for row in readings), "Conferme del ritmo del lettore personale su due browser")
            for shot in bench["screenshots"]:
                if shot["file"] in ("banco-800.png", "banco-900.png"):
                    check(hashes["banco/" + shot["file"]] == shot["sha256"], "Cattura sul nuovo canone non corrispondente")



def verify_ux(directory):
    def evidence(path):
        return json.loads(artifact(directory, path))

    def digest(path):
        return hashlib.sha256(artifact(directory, path)).hexdigest()

    canonical = evidence("regia/canone-integrato.json")
    first = evidence("regia/ingressi.json")
    before = evidence("review/prima/ricevuta.json")
    check(before["sha"] == first["product"] and len(before["controlliFalliti"]) > 0,
          "Serve il controesempio sul prodotto di ingresso")
    engines = {"chromium", "webkit"}
    modes = {"continua", "continua-prima-del-commit", "scelta-in-c6", "passaggi-da-c6",
             "rifiutata", "scaduta", "sostituita", "revocata", "revocata-dopo-montaggio"}
    for stage, sha in (("head", canonical["head"]), ("merge", canonical["product"])):
        check(re.fullmatch(r"[a-f0-9]{40}", sha), f"SHA prodotto F4 invalida in {stage}")
        local = evidence("regia/" + stage + "/gate-locali.json")
        check(local["sha"] == sha and local["tree"] == canonical["tree"] and len(local["gates"]) == 6
              and all(g["exit"] == 0 for g in local["gates"]) and len(local["rientriVerificati"]) >= 8,
              f"Gate del prodotto F4 incompleti in {stage}")
        check(local["profiloScientifico"] == {"sha256": "1a3502eb7459884e9278fd10c11211d5dfae3fa89c4fe489e4c3d116c72a8bba",
              "files": 421}, "Il profilo scientifico differisce dalla base F3")
        review = evidence(f"review/{stage}/ricevuta.json")
        check(review["sha"] == sha and review["tree"] == canonical["tree"] and not review["differenzaLocale"]
              and not review["controlliFalliti"] and {r["motore"] for r in review["profili"]} == engines,
              f"Controprova del ritmo F4 incompleta in {stage}")
        for run in review["profili"]:
            check({c["caso"] for c in run["casi"]} >= modes, "Casi ritmo mancanti")
            for case in run["casi"]:
                received, delivered = case["rispostaCore"], case["rispostaBrowser"]
                check(received["sha256"] == delivered["sha256"] and received["http"] == delivered["http"]
                      and (case["caso"] != "rifiutata" or delivered["http"] == 500)
                      and (case["caso"] != "scaduta" or delivered["http"] == 401),
                      "La risposta al browser deve corrispondere al POST del Core")
        native = evidence(f"review/{stage}/fisica/ricevuta.json")
        check(native["sha"] == sha and native["tree"] == canonical["tree"] and not native["controlliFalliti"]
              and {p["motore"] for p in native["profili"]} == engines
              and all({c["caso"] for c in p["casi"]} == {"continua", "scelta-in-c6", "passaggi-da-c6"}
                      for p in native["profili"]), "Ritmo nel secondo ingresso Fisica")
        access = evidence(f"review/{stage}/corso-distinto.json")
        check(access["sha"] == sha and len(access["profili"]) == 4 and
              {(p["motore"], p["dirittoRevocato"]) for p in access["profili"]} ==
              {(b, c) for b in engines for c in ("C2", "C5")}, "Confronto fra diritto corrente e distinto")
        for profile in access["profili"]:
            retained = profile["dirittoRevocato"] == "C5"
            check(profile["stessaRun"] and profile["stessoDocumento"] == retained
                  and profile["rispostaDigitataConservata"] == retained and profile["tentativi"] == 0,
                  "Continuità della risposta o confine del diritto del quesito")
        editions = evidence(f"percorsi/{stage}/anteprima-autore.json")
        check(editions["prodotto"] == sha and len(editions["lettore"]) == len(editions["editor"]) == len(editions["carta"]) == 6
              and editions["prima"]["numeroLive"] == editions["dopoTutteLeProve"]["numeroLive"] == 991 and
              editions["prima"]["improntaCatalogoLive"] == editions["dopoTutteLeProve"]["improntaCatalogoLive"]
              and editions["ruoli"]["lettoreAccedeAEditor"] == 403 and not editions["erroriBrowser"], "Gate editoriale F4")
        route = evidence(f"percorsi/{stage}/ricevuta-percorsi.json")
        check(route["prodotto"] == sha and not route["modificheLocaliProdotto"] and not route["errori"]
              and len(route["sessioni"]) == 16 and len(route["controlli"]) == 14, f"Percorsi F4 incompleti in {stage}")
        phone = [s for s in route["sessioni"] if s["larghezza"] == 320]
        check(len(phone) == 8 and all(s["risultatoNelFramebuffer"]["pressioniPaginaGiu"] ==
              (1 if s["via"] == "integrale" else 0) for s in phone), "Risultato del compito a 320 CSS px")
        gas = [s for s in route["sessioni"] if s["larghezza"] == 1280 and s["via"] == "integrale" and s["id"] == "C3-E003"]
        check(len(gas) == 2 and all(s["risultatoNelFramebuffer"]["pressioniPaginaGiu"] == 0 for s in gas),
              "Il risultato nel testo completo di E003 a 1280 deve rimanere subito raggiungibile")
        for name, fingerprint in route["immagini"].items():
            check(digest(f"percorsi/{stage}/" + name) == fingerprint, "Cattura del percorso di lettura")
        exams = [p for p in route["verificheValutate"] if "fascicolo" in p]
        check(len(exams) == 6 and len(route["verificheValutate"]) == 12 and
              all(p["quesiti"] == 31 and p["aiuti"] == p["soluzioniIniziali"] == 0 for p in exams),
              "Confini degli esami sigillati o del diario")
        visual = evidence(f"disegno/{stage}/misure.json")
        check(visual["sha"] == sha and visual["tree"] == canonical["tree"] and not visual["fileModificatiNelPackage"]
              and visual["status"] == "PASS" and {r["engine"] for r in visual["browsers"]} == engines,
              f"Resa grafica F4 in {stage}")
        for run in visual["browsers"]:
            narrow = [g for g in run["graph"] if g["label"] in ("iniziale-320", "ristretto-320")]
            check(len(narrow) == 2 and all(g["viewport"] == g["documentWidth"] == 320 and len(g["labels"]) == 7
                  and min(t["fontCSS"] for t in g["labels"]) >= 14 and g["timeUnitInk"]["height"] >= 12 for g in narrow),
                  "Etichette dopo il ridimensionamento del primo Q027")
        for shot in visual["captures"]:
            check(digest(f"disegno/{stage}/" + shot["file"]) == shot["sha256"], "Impronta del framebuffer")
        keyboard = evidence(f"disegno/{stage}/tastiera-pista.json")
        check(keyboard["sha"] == sha and keyboard["status"] == "PASS" and
              not keyboard["fileModificatiNelPackage"] and {r["engine"] for r in keyboard["journeys"]} == engines,
              "Rientro alla pista e al disegno da tastiera")
        sheets = evidence(f"disegno/{stage}/carte.json")
        for name in ("E007", "Campo"):
            sheet = sheets[name]
            check(sheet["esito"] == "PASS" and len(sheet["dopoPoppler"]) == 5 and all(sheet["dopoPoppler"].values())
                  and digest(f"disegno/{stage}/{name}-annotato.pdf") == sheet["sha256Annotato"], "Consegna A4")
    pr = evidence("regia/ci-pr.json")
    push = evidence("regia/ci-push.json")
    check(pr["sha"] == canonical["head"] and pr["pullRequest"]["number"] == 381
          and pr["pullRequest"]["headRefOid"] == canonical["head"]
          and all(job["state"] in {"SUCCESS", "SKIPPED"} for job in pr["jobs"])
          and len([job for job in pr["jobs"] if job["state"] == "SUCCESS"]) >= 20, "Gate della PR di prodotto")
    workflows = {r["name"]: r for r in push["workflows"]}
    check(push["sha"] == canonical["product"] and {"Officina di Fisica", "Cric corpus engineering"} <= workflows.keys()
          and all(r["headSha"] == push["sha"] and r["databaseId"] and r["url"].endswith("/" + str(r["databaseId"]))
                  for r in workflows.values()), "Run GitHub del push del merge effettivo")
    check(ux + "/regia/verifica-push.py" in files and ".github/workflows/cric-f4-ux.yml" in files,
          "Verifica degli esiti terminali degli esatti run push di prodotto")
    sheet = evidence("scheda-tutor/verifica.json")
    check(sheet["decisioneDiAndrea"] == "Usare il solo CRIC anche sulla scheda tutor" and sheet["pagine"] == 1
          and sheet["formato"] == "A4" and len(sheet["etichetteEstratteConPoppler"]) == 7
          and all(digest("scheda-tutor/" + name) == fingerprint for name, fingerprint in sheet["sha256"].items()),
          "Scheda tutor scelta da Andrea e originali di stampa")
    public = evidence("regia/pubblico-uscita.json")
    check(public["healthBefore"] == public["healthAfter"] and
          all(public["guestGET"][f"/api/course/C{i}"]["mode"] == "verifica" for i in range(1, 7)),
          "Stato pubblico F4 da riconciliare")
    check(canonical["product"] != canonical["head"] and canonical["parents"] == [first["product"], canonical["head"]],
          "La ricevuta deve identificare entrambi i genitori del merge ordinario")


handoff = docs + "/HANDOFF-ASTRA-CLAUDE.md"
start = docs + "/START-HERE-20261202.md"
radar = docs + "/RESEARCH-RADAR-20261202.md"
next_page = "docs/ops/NEXT-SESSION-PROMPT.md"
current = page(handoff).split("\n## Consegne precedenti", 1)[0]
outcomes = re.findall(r"^(\d+)\. ", section(mandate.decode(), "29. Risultati attesi"), re.M)
coverage = section(current, "Dal mandato a ciò che è disponibile")
phase = dossier + "/fase-1"
research = dossier + "/fase-2"
has_research = research + "/README.md" in files
didactics = dossier + "/fase-3"
has_didactics = didactics + "/README.md" in files
ux = dossier + "/fase-4"
has_ux = ux + "/README.md" in files
tutor = dossier + "/fase-5"
has_tutor = tutor + "/README.md" in files
revision_mandate = docs + "/REVISIONE-DIDATTICA-20261204.md"
revision = docs + "/evidence/revisione-didattica-20261204"
has_revision = revision_mandate in files
baseline = phase + "/baseline.json"
phase_home = phase + "/README.md"
phase_pages = {}
phase_result = ""
if any(path.startswith(phase + "/") for path in files):
    check(baseline in files and phase_home in files, "Baseline o verbale della fase 1 mancante")
    header = ["N. e requisito", "Natura", f"Stato reale in F{5 if has_tutor else 4 if has_ux else 3 if has_didactics else 2 if has_research else 1}", "Fonte", "Prova e perimetro", "Lacuna da chiudere",
              "Dipendenze", "Responsabile", "Fase"]
    matrix = list(table_rows(coverage))
    check(header in matrix, "Intestazioni dei nove campi della matrice mancanti")
    mapped = []
    for cells in matrix:
        if cells == header or all(re.fullmatch(r":?-{3,}:?", field) for field in cells):
            continue
        number = re.fullmatch(r"(\d+) · (\S.*)", cells[0])
        check(number and len(cells) == 9 and all(field and field not in {"—", "-"} for field in cells),
              f"Risultato privo di numero individuale o di uno dei nove campi: {cells[0]}")
        check(re.fullmatch(r"F[1-7]", cells[-1]), f"Fase di chiusura non valida: {cells[0]}")
        mapped.append(number.group(1))
    check(mapped == outcomes, "La matrice deve contenere ciascun risultato del mandato una volta, in ordine")
    courses = []
    for cells in table_rows(section(current, "Prontezza dei sei corsi")):
        course = re.match(r"^\*\*(C\d+) · ", cells[0])
        if course:
            check(len(cells) == 3 and all(cells), f"Prontezza incompleta per {course.group(1)}")
            courses.append(course.group(1))
    check(courses == [f"C{i}" for i in range(1, 7)] and set(courses) == set(json.loads(artifact(phase, "catalogo.json"))["courses"]),
          "Le schede di prontezza C1–C6 e i corsi della ricevuta devono coincidere")
    next_phase = 6 if has_tutor else 5 if has_ux else 4 if has_didactics else 3 if has_research else 2
    next_prompt = section(current, "Prompt per una nuova chat")
    if has_revision:
        # La direttiva del titolare del 4 dicembre sospende F6. Non richiedere
        # il prompt superato, ma controllare mandato, prove e consegna corrente.
        required_revision = {revision + "/" + name for name in
                             ("README.md", "AUDIT-REALE.md", "INVENTARIO-SCHERMATE.md", "audit-manifest.json")}
        check(required_revision <= files, "Dossier della revisione didattica incompleto")
        directive = page(revision_mandate)
        proposal = page(revision + "/README.md")
        check("È sospesa l’espansione funzionale" in directive and "F6 commerciale" in directive
              and "R1 non accettata" in current and "Andrea pendente" in current,
              "La revisione deve dichiarare espansione/F6 sospese e accettazione di Andrea pendente")
        check("revisione dell’esperienza didattica" in next_prompt
              and "non avviare i vecchi prompt F6" in next_prompt
              and tutor + "/PROMPT-F6.md" in files,
              "Manca il prompt della revisione o la conservazione del prompt F6 storico")
        check(all(value in proposal for value in (
                  "Racconto continuo", "Spiegazione affiancata", "lettore attuale del canone",
                  "revision/cric-esperienza-didattica-20261204",
                  "python3 officina-di-fisica/tools/revision_preview.py --open",
                  "non è un URL pubblico", "Valutazione di Andrea")),
              "La consegna R1 deve collegare alternative, riferimento, riproduzione e valutazione personale")
        audit = json.loads(contents(revision + "/audit-manifest.json"))
        check(audit["acceptance"] == "pending_Andrea" and audit["synthetic_state_only"] is True,
              "L’audit non deve attribuire accettazione umana o dati reali alla prova sintetica")
        images = audit["images"]
        paths = {shot["path"] for shot in images}
        check(len(images) == len(paths) == 51 and paths == {
                  posixpath.relpath(path, revision) for path in files
                  if path.startswith(revision + "/schermi/") and path.endswith(".jpg")},
              "Le 51 catture dell’audit e il manifest devono coincidere senza duplicati")
        for shot in images:
            data = artifact(revision, shot["path"])
            check(data.startswith(b"\xff\xd8") and hashlib.sha256(data).hexdigest() == shot["sha256"]
                  and shot["origin"] in {"public", "local_canonical"},
                  f"Cattura di audit alterata o provenienza assente: {shot['path']}")
    else:
        check(f"fase {next_phase}" in next_prompt.casefold(),
              f"Prompt autonomo di fase {next_phase} mancante")
    launch = docs + "/LAUNCH-20261202.md"
    runlog = "docs/ops/ARDESIA-RUNLOG.md"
    phase_pages[launch] = section(page(launch), "Piano a ritroso dal 10 dicembre")
    phase_pages[runlog] = "\n".join(block for block in re.split(r"(?=^## )", page(runlog), flags=re.M)
                                    if "fase-1/README.md" in block)
    phase_pages[dossier + "/README.md"] = page(dossier + "/README.md").split("\n## ", 1)[0]
    phase_pages.update({path: page(path) for path in files if path.startswith(phase + "/") and path.endswith(".md")})
    verify_science_archive(phase, json.loads(contents(baseline)))
    screenshots = 0
    stages = ["base", "correzione"]
    if phase + "/ubuntu/ricevuta.json" in files:
        stages.append("ubuntu")
    for stage in stages:
        folder = phase + "/" + stage
        screenshots += verify_screenshots(folder, json.loads(artifact(folder, "ricevuta.json"))["screenshots"])
    review = phase + "/review"
    builds = json.loads(artifact(review, "verifica.json"))["builds"]
    screenshots += verify_screenshots(review, [build["screenshot"] for build in builds if build.get("screenshot")])
    phase_result = f" Prontezza C1–C6, archivio scientifico e {screenshots} schermate verificati."
else:
    rows = re.findall(r"^\| ([\d, ]+) · ", coverage, re.M)
    mapped = [n for row in rows for n in re.findall(r"\d+", row)]
check(len(outcomes) == source["expectedOutcomesInSection29"] and Counter(mapped) == Counter(outcomes),
      "Il raccordo con i risultati attesi contiene numeri mancanti o duplicati")

entry_pages = {
    handoff: current,
    start: page(start).split("\n## Mandato e ricognizioni", 1)[0],
    next_page: page(next_page).split("\n## Consegne precedenti", 1)[0],
    radar: section(page(radar), "Registro delle opportunità"),
    dossier + "/pubblico/README.md": page(dossier + "/pubblico/README.md"),
    **phase_pages,
}
if has_research:
    verify_research(research)
    mapping = docs + "/RECOVERY-MAP-20261202.md"
    entry_pages[mapping] = section(page(mapping), "Inventario verificato per la fase 2")
    entry_pages[radar] = page(radar).split("\n## Ricognizioni precedenti del 2 dicembre", 1)[0]
    entry_pages[launch] = page(launch).split("\n## Mandato originario", 1)[0]
    entry_pages.update({p: page(p) for p in files if p.startswith(research + "/") and p.endswith(".md")})
    opportunity_ids = re.findall(r"^\| OP-(\d+) ·", section(page(radar), "Registro delle opportunità"), re.M)
    check(opportunity_ids == [f"{n:02d}" for n in range(1, 15)], "Registro OP-01–14 incompleto o duplicato")
    phase_result += " Fase 2: 12 confronti lettore, 7 controprove, 36 risposte locali, 3 direzioni visive e inventario verificati."
if has_didactics:
    verify_didactics(didactics)
    entry_pages.update({p: page(p) for p in files if p.startswith(didactics + "/") and p.endswith(".md")})
    phase_result += " Fase 3: 27 confronti editoriali, 6 A4, 16 profili, 3 esami sigillati e 362 letture del banco verificati."
if has_ux:
    verify_ux(ux)
    entry_pages.update({p: page(p) for p in files if p.startswith(ux + "/") and p.endswith(".md")})
    phase_result += " Fase 4: salvataggi HTTP autentici, scelte di lettura, confini degli esami, framebuffer e A4 su head e merge verificati."
if has_tutor:
    entry_pages.update({p: page(p) for p in files if p.startswith(tutor + "/") and p.endswith(".md")})
    phase_result += " Fase 5 collegata al verbale del tutor e al prompt F6 storico." if has_revision else " Fase 5 collegata al verbale del tutor e al prompt F6."
if has_revision:
    entry_pages[revision_mandate] = page(revision_mandate)
    entry_pages.update({p: page(p) for p in files if p.startswith(revision + "/") and p.endswith(".md")})
    phase_result += " R1: mandato, riproduzione e 51 catture verificati; F6 sospesa e accettazione di Andrea pendente. Nessun verdetto di qualità didattica."
checked = set()
links_to_revision = set()
links_to_revision_dossier = set()
links_to_tutor = set()
links_to_ux = set()
links_to_phase = set()
links_to_didactics = set()
for path, text in entry_pages.items():
    for href in re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", text):
        url = urlsplit(href)
        if url.scheme or url.netloc:
            continue
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), unquote(url.path))) if url.path else path
        check(target in files or target in directories, f"Destinazione mancante da {path}: {href}")
        if target == revision_mandate:
            links_to_revision.add(path)
        if target == revision + "/README.md":
            links_to_revision_dossier.add(path)
        if target == tutor + "/README.md":
            links_to_tutor.add(path)
        if target == ux + "/README.md":
            links_to_ux.add(path)
        if target == didactics + "/README.md":
            links_to_didactics.add(path)
        if target == phase_home:
            links_to_phase.add(path)
        if url.fragment:
            check(target in files, f"Un collegamento a cartella non può identificare una sezione: {href}")
            # I titoli usati da questi ingressi sono testo semplice. GitHub conserva lettere accentate e trattini.
            anchors = {re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
                       for title in re.findall(r"^#{1,6} (.+)$", page(target), re.M)}
            check(unquote(url.fragment) in anchors, f"Sezione mancante da {path}: {href}")
        checked.add((path, href))

if phase_pages:
    expected_links = {handoff, start, next_page, launch, runlog, dossier + "/README.md"}
    check(expected_links <= links_to_phase,
          f"Collegamento al verbale di fase 1 mancante da {', '.join(sorted(expected_links - links_to_phase))}")
if has_didactics:
    required = {handoff, start, next_page, launch, runlog, dossier + "/README.md"}
    check(required <= links_to_didactics,
          f"Collegamento alla prova F3 mancante da {', '.join(sorted(required - links_to_didactics))}")
if has_ux:
    required = {handoff, start, next_page, launch, runlog, dossier + "/README.md"}
    check(required <= links_to_ux,
          f"Collegamento alla prova F4 mancante da {', '.join(sorted(required - links_to_ux))}")
if has_tutor:
    required = {handoff, start, next_page, launch, runlog, dossier + "/README.md"}
    check(required <= links_to_tutor, f"Collegamento alla prova F5 mancante da {', '.join(sorted(required - links_to_tutor))}")
if has_revision:
    required = {handoff, start, next_page, launch}
    check(required <= links_to_revision and required <= links_to_revision_dossier,
          "Ogni ingresso corrente deve collegare sia il mandato vigente sia il dossier R1")
print(f"Mandato integro, {len(chapters)} sezioni, {len(mapped)}/{len(outcomes)} risultati raccordati, "
      f"{len(checked)} collegamenti locali con destinazione verificata.{phase_result}")
