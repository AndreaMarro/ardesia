"""Produce a local, reviewable book-link patch; never edit the archived source."""
from __future__ import annotations

import bisect
import difflib
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent.parent
if len(sys.argv) != 4:
    raise SystemExit("Usage: build-candidate.py NEW_OUTPUT ORIGINAL_MANUAL_TEX ORIGINAL_C2_TEX")
OUTPUT = Path(sys.argv[1]).resolve()
if OUTPUT.exists():
    raise SystemExit("Use a new output directory; do not overwrite existing evidence")
OUTPUT.mkdir(parents=True)
SOURCE = Path(sys.argv[2]).resolve()
ARCHIVE = "docs/cric-memory/evidence/biblioteca-manuale-20261210/manuale/Fisica_per_Medicina_Semestre_Filtro_2026-27.tex"
SOURCE_SHA256 = "4c072edcea72e466d35c01c44dfb6b3aa8cb389d99cda39f9bc1ff4b9218f1e8"
raw = SOURCE.read_bytes()
assert hashlib.sha256(raw).hexdigest() == SOURCE_SHA256
original = raw.decode("utf-8")
observed = datetime.now(ZoneInfo("Europe/Rome")).isoformat()

sources = [
    {
        "page_id": "u2t2", "printed_page": 72,
        "url": "https://pressbooks.bccampus.ca/collegephysics/chapter/variation-of-pressure-with-depth-in-a-fluid/",
        "old_label": "College Physics · 11.4",
        "new_label": "Pressione e profondità · 11.4",
        "caption": "College Physics 11.4 apre un capitolo pubblico in inglese sulla pressione in profondità. Confronta la derivazione della legge con l'equilibrio della colonna in questa pagina.",
        "web_ref": "turn830408782view0",
    },
    {
        "page_id": "u2t3", "printed_page": 73,
        "url": "https://pressbooks.bccampus.ca/collegephysics/chapter/gauge-pressure-absolute-pressure-and-pressure-measurement/",
        "old_label": "College Physics · 11.6",
        "new_label": "Pressioni e manometri · 11.6",
        "caption": "College Physics 11.6 apre un capitolo pubblico in inglese sulla pressione relativa, su quella assoluta e sui manometri. Cerca il riferimento atmosferico prima di confrontare le colonne.",
        "web_ref": "turn830408782view1",
    },
    {
        "page_id": "u2t4", "printed_page": 74,
        "url": "https://pressbooks.bccampus.ca/collegephysics/chapter/pascals-principle/",
        "old_label": "College Physics · 11.5",
        "new_label": "Pascal e pistoni · 11.5",
        "caption": "College Physics 11.5 apre un capitolo pubblico in inglese sul principio di Pascal e sui pistoni idraulici. Confronta il rapporto fra forze e aree con il modello usato qui.",
        "web_ref": "turn830408782view2",
    },
]

old_guide = r"\note{La sigla CRIC in alto riapre questa pagina. Il colore identifica un corso. Una freccia obliqua apre una risorsa sul web. I codici delle lezioni rimangono uguali nei quaderni separati.}"
new_guide = r"\note{CRIC riapre questa pagina. Indice, codici e frecce orizzontali portano a pagine del libro; Fonti apre la bibliografia commentata del corso. La freccia obliqua apre una risorsa esterna. Nelle anteprime sono attivi solo i rimandi alle pagine incluse. I codici delle lezioni rimangono uguali nei quaderni separati.}"
assert original.count(old_guide) == 1
def describe_sources(text: str) -> str:
    for source in sources:
        start = text.index(r"\markpage{" + source["page_id"] + "}")
        end = text.index(r"\markpage{", start + 1)
        section = text[start:end]
        old_link = r"\web{" + source["url"] + "}{" + source["old_label"] + "}"
        new_link = r"\web{" + source["url"] + "}{" + source["new_label"] + "}"
        assert section.count(old_link) == 1
        assert section.count(r"\ways{") == 1
        section = section.replace(old_link, new_link).replace(
            r"\ways{", r"\vskip8pt\note{\textbf{La fonte collegata}\enspace " + source["caption"] + "}\n" + r"\ways{", 1
        )
        text = text[:start] + section + text[end:]
    return text

candidate = describe_sources(original.replace(old_guide, new_guide))

url_pattern = re.compile(r"\\web\{(https?://[^}]+)\}\{")
old_urls = url_pattern.findall(original)
new_urls = url_pattern.findall(candidate)
assert old_urls == new_urls
page_pattern = re.compile(r"\\markpage\{([^}]+)\}\{([^}]+)\}\{([^}]+)\}")
assert page_pattern.findall(original) == page_pattern.findall(candidate)

# Parse balanced labels without evaluating TeX. Page IDs are the manual's named
# destinations, not inferred printed-page counts.
marks = list(page_pattern.finditer(original))
starts = [m.start() for m in marks]
inventory = []
for m in url_pattern.finditer(original):
    i = m.end(); depth = 1; begin = i
    while depth and i < len(original):
        if original[i] == "{" and (i == 0 or original[i-1] != "\\"): depth += 1
        if original[i] == "}" and (i == 0 or original[i-1] != "\\"): depth -= 1
        i += 1
    assert depth == 0
    page_index = bisect.bisect_right(starts, m.start()) - 1
    page = marks[page_index] if page_index >= 0 else None
    verified = next((s for s in sources if s["url"] == m.group(1)), None)
    inventory.append({
        "source_line": original.count("\n", 0, m.start()) + 1,
        "page_id": page.group(1) if page else None,
        "page_title_tex": page.group(3) if page else None,
        "url_tex": m.group(1), "label_tex": original[begin:i-1],
        "destination_read_status": "public_english_content_read" if verified else "not_checked_in_this_increment",
        "destination_read_at": "2026-12-11T01:23:51.834621+01:00" if verified else None,
        "destination_web_ref": verified["web_ref"] if verified else None,
        "placement_relevance_reviewed": bool(verified and page and page.group(1) == verified["page_id"]),
    })

(OUTPUT / "candidate").mkdir(parents=True, exist_ok=True)
candidate_path = OUTPUT / "candidate/manuale-link-descritti.tex"
candidate_path.write_text(candidate, encoding="utf-8")
patch = "".join(difflib.unified_diff(original.splitlines(True), candidate.splitlines(True), fromfile="a/"+ARCHIVE, tofile="b/"+ARCHIVE))
# The original LEGGIMI requires that independent course editions stay aligned.
c2_source = Path(sys.argv[3]).resolve()
c2_raw = c2_source.read_bytes()
assert hashlib.sha256(c2_raw).hexdigest() == "b0ca526b295bd45838e650919121959ed4d4162a1adcc61afdeaccaa328dc26c"
c2_original = c2_raw.decode("utf-8")
c2_candidate = describe_sources(c2_original)
assert url_pattern.findall(c2_original) == url_pattern.findall(c2_candidate)
assert page_pattern.findall(c2_original) == page_pattern.findall(c2_candidate)
c2_candidate_path = OUTPUT / "candidate/C2-link-descritti.tex"
c2_candidate_path.write_text(c2_candidate, encoding="utf-8")
c2_archive = str(Path(ARCHIVE).parent / "sorgenti/C2.tex")
patch += "".join(difflib.unified_diff(c2_original.splitlines(True), c2_candidate.splitlines(True), fromfile="a/"+c2_archive, tofile="b/"+c2_archive))
(OUTPUT / "manuale-link-descritti.patch").write_text(patch, encoding="utf-8")
(OUTPUT / "external-link-inventory.json").write_text(json.dumps({
    "observed_at": observed, "source_archive_sha": "45a781a20b51fde3dad9990b24815975cbe2ce18",
    "source_path": ARCHIVE, "source_sha256": SOURCE_SHA256,
    "web_call_count": len(inventory), "distinct_url_count": len(set(old_urls)),
    "distinct_destinations_read": len(sources), "inventory": inventory,
}, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
receipt = {
    "observed_at": observed, "timezone": "Europe/Rome", "source_path": ARCHIVE,
    "source_sha256": SOURCE_SHA256,
    "candidate_sha256": hashlib.sha256(candidate_path.read_bytes()).hexdigest(),
    "patch_sha256": hashlib.sha256(patch.encode()).hexdigest(),
    "scope": "Navigation legend on page 2 and descriptions/labels of three sources on pages 72–74; local candidate only.",
    "destinations_unchanged": True, "named_pages_unchanged": True,
    "web_calls": len(old_urls), "distinct_urls": len(set(old_urls)),
    "sources_read": sources,
    "independent_edition": {"source_path": c2_archive, "source_git_blob": "a9a5ecf591301d997b33348188fa08dc2cc7b53f", "source_sha256": hashlib.sha256(c2_raw).hexdigest(), "candidate_sha256": hashlib.sha256(c2_candidate_path.read_bytes()).hexdigest(), "scope": "Same three source descriptions and link labels; all other content preserved."},
    "web_destinations_rechecked_during_build": False,
    "not_claimed": ["All 148 destinations tested", "all book content reviewed", "publication", "notebook access verified", "PDF reader click test"],
}
(OUTPUT / "link-description-receipt.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(json.dumps({k:v for k,v in receipt.items() if k != "sources_read"}, ensure_ascii=False, indent=2))
