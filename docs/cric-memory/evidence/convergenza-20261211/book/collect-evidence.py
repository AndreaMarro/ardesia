"""Read-only evidence for the 16-page visual sample. No source modification."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from collections import Counter
import hashlib
import json
import fitz

ROOT = Path(__file__).resolve().parent
NEW = ROOT / "source/manuale-nuova-copertina.pdf"
OLD = ROOT / "source/manuale-archiviato.pdf"
EXCERPT = ROOT.parent / "landing-20261211/candidate/estratto-fluidi.pdf"
PAGES = [1, 38, 39, 72, 73, 74, 87, 88, 114, 115, 146, 147, 182, 183, 206, 207]
TITLES = {1: "Copertina nuova", 38: "C1.14 — L’inversione al settimo secondo", 39: "C1.15 — La stessa corsa in tre grafici", 72: "C2.02 — Stevino e la scelta dello zero", 73: "C2.03 — Due colonne per misurare la pressione", 74: "C2.04 — Pascal e il costo del guadagno di forza", 87: "C2.15 — La legge di Poiseuille", 88: "C2.16 — Il raggio cambia. Che cosa resta fisso?", 114: "C3.11 — Primo principio e verso degli scambi", 115: "C3.12 — L’area che misura il lavoro", 146: "C4.13 — Quante cariche attraversano un filo", 147: "C4.14 — Cosa mantiene fisso una pila ideale", 182: "C5.16 — L’energia di un singolo fotone", 183: "C5.17 — Contare i fotoni in un impulso", 206: "C6.08 — A chi appartengono i joule?", 207: "C6.09 — Un salto di potenziale"}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def luminance(rgb):
    return sum(weight * (value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4) for value, weight in zip(rgb, [.2126, .7152, .0722]))

new, old, excerpt = fitz.open(NEW), fitz.open(OLD), fitz.open(EXCERPT)
pages = []
for number in PAGES:
    page = new[number - 1]
    spans = [span for block in page.get_text("dict")["blocks"] if block["type"] == 0 for line in block["lines"] for span in line["spans"]]
    body = [span for span in spans if len(span["text"]) > 35 and span["font"] == "URWPalladioL-Roma"]
    fills = [drawing["fill"] for drawing in page.get_drawings() if drawing["fill"]]
    answer_contrast = None
    if fills:
        foreground = (72 / 255, 95 / 255, 106 / 255)
        answer_contrast = round((luminance(fills[-1]) + .05) / (luminance(foreground) + .05), 3)
    entry = {
        "pdf_page_1_based": number,
        "printed_page": number if number != 1 else None,
        "title": TITLES[number],
        "visually_inspected": True,
        "visual_scope": "Original PDF rendered by PyMuPDF at 1.7x and opened as an image; no browser test",
        "render_png": f"renders/pdf-{number:03}.png",
        "render_sha256": sha(ROOT / f"renders/pdf-{number:03}.png"),
        "text_spans_outside_page": [span["text"] for span in spans if not page.rect.contains(fitz.Rect(span["bbox"]))],
        "long_body_text_font_range_pt": [round(min(span["size"] for span in body), 3), round(max(span["size"] for span in body), 3)] if body else None,
        "answer_text_contrast_srgb_estimate": answer_contrast,
        "visible_clipping_observed": False,
    }
    if number != 1:
        entry["text_equal_to_archive"] = page.get_text() == old[number - 1].get_text()
        entry["pixels_equal_to_archive_at_1_7x"] = page.get_pixmap(matrix=fitz.Matrix(1.7, 1.7), alpha=False).samples == old[number - 1].get_pixmap(matrix=fitz.Matrix(1.7, 1.7), alpha=False).samples
    pages.append(entry)

links = []
for index, page in enumerate(excerpt):
    for link in page.get_links():
        links.append({"excerpt_page_1_based": index + 1, "kind": link["kind"], "target_page_1_based": link["page"] + 1 if "page" in link else None, "uri": link.get("uri"), "named_destination": link.get("nameddest"), "internal_target_within_excerpt": 0 <= link["page"] < len(excerpt) if "page" in link else None})

cover_image = new[0].get_images(full=True)[0]
cover_rect = new[0].get_image_rects(cover_image[0])[0]
evidence = {
    "schema_version": 1,
    "observed_at": datetime.now(ZoneInfo("Europe/Rome")).isoformat(timespec="seconds"),
    "timezone": "Europe/Rome",
    "review_type": "Visual sample and structural checks; not full scientific or accessibility certification",
    "source": {
        "repository": "AndreaMarro/ardesia", "pr": 405, "commit": "25965bf8da689883f7a1a4ac28bbf629ae65b52a",
        "path": "officina-di-fisica/static/manuale/fisica-per-medicina.pdf", "git_blob_sha": "7c245a4caa7d21bf6ff91451d6995768092eacd7",
        "sha256": sha(NEW), "bytes": NEW.stat().st_size, "pages": len(new), "page_size_pt": list(new[0].rect), "metadata": new.metadata,
        "language": new.xref_get_key(new.pdf_catalog(), "Lang"), "structure_tree_root": new.xref_get_key(new.pdf_catalog(), "StructTreeRoot"), "outline_items": len(new.get_toc()), "embedded_files": new.embfile_names(),
        "cover_image_pixels": [cover_image[2], cover_image[3]], "cover_image_rect_pt": list(cover_rect), "cover_effective_dpi": [round(cover_image[2] / (cover_rect.width / 72), 2), round(cover_image[3] / (cover_rect.height / 72), 2)],
    },
    "archive": {"commit": "b837bcf584b7bc5e54186992ee28956a5791e195", "path": "docs/cric-memory/evidence/biblioteca-manuale-20261210/manuale/Fisica_per_Medicina_Semestre_Filtro_2026-27.pdf", "git_blob_sha": "0189a7a469066463643251bc9d84063daa1c9304", "sha256": sha(OLD), "bytes": OLD.stat().st_size, "pages": len(old)},
    "sample": {"visual_pages_count": len(PAGES), "internal_pages_compared": len(PAGES) - 1, "uninspected_pages_count": len(new) - len(PAGES), "pages": pages},
    "excerpt": {"sha256": sha(EXCERPT), "bytes": EXCERPT.stat().st_size, "pages": len(excerpt), "printed_pages": [72, 73, 74], "embedded_files": excerpt.embfile_names(), "active_links": links},
    "checks_not_run": ["Complete 233-page visual audit", "Browser or phone rendering", "Screen-reader or PDF/UA validation", "Print proof", "External source availability/freshness", "Full scientific/editorial review", "New LaTeX compilation"],
    "distribution": "Report and manifest may be committed; source PDFs and full-page audit renders remain internal. No new complete PDF published.",
}
(ROOT / "evidence.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")
print(json.dumps({"observed_at": evidence["observed_at"], "visual_pages": len(PAGES), "uninspected_pages": len(new)-len(PAGES), "all_internal_sample_pixels_equal": all(page.get("pixels_equal_to_archive_at_1_7x", True) for page in pages), "out_of_page_text_spans": sum(len(page["text_spans_outside_page"]) for page in pages), "excerpt_links": len(links)}, ensure_ascii=False))
