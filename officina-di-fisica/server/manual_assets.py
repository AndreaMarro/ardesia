"""Serve the fixed book edition through the existing course access authority.

Only presentation metadata, the cover and reader CSS are public. Chapter and
plate access follows the course declared by the edition; the complete PDF
requires every course. No new grants or session authority are introduced.
"""
import json
import mimetypes
import re

PUBLIC_MANUAL_FILES = frozenset({"copertina.webp", "indice.json", "lettura.css"})
MANUAL_COURSES = tuple(f"C{number}" for number in range(1, 7))
SHARED_CHAPTERS = frozenset({"apertura", "base", "bibliografia"})


def read_manual(root, db, user, rows, parts):
    from .store import entitled, require

    name = "/".join(parts)
    manual = (root / "static" / "manuale").resolve()
    path = (manual / name).resolve()
    require(path.is_relative_to(manual) and path.is_file(), "Pagina del manuale non trovata.", 404)
    if name not in PUBLIC_MANUAL_FILES:
        chapter = None
        if name == "fisica-per-medicina.pdf":
            allowed = all(entitled(db, user, rows, course) for course in MANUAL_COURSES)
        else:
            if len(parts) == 1 and name.endswith(".json"):
                chapter = name.removesuffix(".json")
            elif len(parts) == 2 and parts[0] == "tavole" and re.fullmatch(r"[a-z0-9_-]+[.]svg", parts[1]):
                page_id = parts[1].removesuffix(".svg")
                index = json.loads((manual / "indice.json").read_text(encoding="utf-8"))
                chapter = next((page["chapter"] for page in index if page["id"] == page_id), None)
            require(chapter in MANUAL_COURSES or chapter in SHARED_CHAPTERS,
                    "Pagina del manuale non trovata.", 404)
            allowed = (entitled(db, user, rows, chapter) if chapter in MANUAL_COURSES
                       else any(entitled(db, user, rows, course) for course in MANUAL_COURSES))
        require(allowed, "Accedi con un account abilitato al percorso per leggere questo materiale. Le anteprime restano pubbliche.", 403)
    return (path.read_bytes(), mimetypes.guess_type(path.name)[0] or "application/octet-stream",
            {"Cache-Control": "no-store"})


def access_notice():
    """Useful direct-navigation response; fetch requests still receive JSON."""
    return ("<!doctype html><html lang=\"it\"><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>Accesso al manuale · CRIC</title><link rel=\"stylesheet\" href=\"/style.css\">"
            "<main><h1>Questo materiale richiede l’accesso al percorso</h1>"
            "<p>I capitoli seguono i corsi abilitati sul tuo account. Il PDF integrale richiede l’accesso a tutti e sei i corsi.</p>"
            "<p><a href=\"/studente.html#accedi/entra/oggi\">Accedi al tuo account</a></p>"
            "<p><a href=\"https://cric.studio/materiali/\">Esplora le anteprime pubbliche</a> · "
            "<a href=\"/manuale.html#indice\">Consulta l’indice del manuale</a></p></main></html>").encode("utf-8")
