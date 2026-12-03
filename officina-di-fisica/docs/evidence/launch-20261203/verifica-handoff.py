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
baseline = phase + "/baseline.json"
phase_home = phase + "/README.md"
phase_pages = {}
phase_result = ""
if any(path.startswith(phase + "/") for path in files):
    check(baseline in files and phase_home in files, "Baseline o verbale della fase 1 mancante")
    header = ["N. e requisito", "Natura", ("Stato reale in F2" if has_research else "Stato reale in F1"), "Fonte", "Prova e perimetro", "Lacuna da chiudere",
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
    next_phase = 3 if has_research else 2
    check(f"fase {next_phase}" in section(current, "Prompt per una nuova chat").casefold(),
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
checked = set()
links_to_phase = set()
for path, text in entry_pages.items():
    for href in re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", text):
        url = urlsplit(href)
        if url.scheme or url.netloc:
            continue
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), unquote(url.path))) if url.path else path
        check(target in files, f"Destinazione mancante da {path}: {href}")
        if target == phase_home:
            links_to_phase.add(path)
        if url.fragment:
            # I titoli usati da questi ingressi sono testo semplice. GitHub conserva lettere accentate e trattini.
            anchors = {re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
                       for title in re.findall(r"^#{1,6} (.+)$", page(target), re.M)}
            check(unquote(url.fragment) in anchors, f"Sezione mancante da {path}: {href}")
        checked.add((path, href))

if phase_pages:
    expected_links = {handoff, start, next_page, launch, runlog, dossier + "/README.md"}
    check(expected_links <= links_to_phase,
          f"Collegamento al verbale di fase 1 mancante da {', '.join(sorted(expected_links - links_to_phase))}")
print(f"Mandato integro, {len(chapters)} sezioni, {len(mapped)}/{len(outcomes)} risultati raccordati, "
      f"{len(checked)} collegamenti locali con destinazione verificata.{phase_result}")
