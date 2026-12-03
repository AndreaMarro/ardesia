"""Mount the optional discipline runtime alongside the published Physics application."""
import hmac
import json
import mimetypes
import os
import posixpath
import time
from pathlib import Path
from urllib.parse import unquote, urlparse

from server import commerce, store
from server.adapters import hosted
from server.adapters.orders import SQLiteOrders
from server.application import orders
from server.web import Handler as PhysicsHandler
from server.web import draft_scope

from . import editions, resource_cases, study
from .rational import compare
from .frontend import PHYSICS_HOST_ASSETS, physics_host_asset, public_asset

ROOT = Path(__file__).resolve().parent
CONTRACTS = ROOT / "contracts"
PHYSICS_HOST_ROUTES = {"/" + name: name for name in PHYSICS_HOST_ASSETS}


class DisciplineOrders(SQLiteOrders):
    def courses(self):
        return super().courses() + editions.sale_courses(self.db)

    def course_title(self, course):
        if course.startswith("D~"):
            row = next((c for c in editions.sale_courses(self.db) if c["id"] == course), None)
            store.require(row, "Percorso non disponibile.", 404)
            return row["title"]
        return super().course_title(course)


class Handler(PhysicsHandler):
    def dispatch_officina(self, write):
        path = unquote(urlparse(self.path).path)
        canonical = "/" + posixpath.normpath(path).lstrip("/")
        # The parent endpoint validates origins, JSON, sessions and access to protected assets.
        # Bound discipline request bodies before delegating their parsing to the shared transport.
        if write and canonical.lower().startswith(("/api/v1/mathematics/", "/api/v1/disciplines/", "/api/v1/resource-cases")):
            length = self.headers.get("Content-Length", "")
            limit = 16384 if canonical.lower().startswith("/api/v1/resource-cases") else 8192
            if not length.isascii() or not length.isdecimal() or len(length) > 5 or not 0 < int(length) <= limit:
                self.started = time.monotonic()
                self.close_connection = True
                return self.response({"error": "Richiesta troppo grande o vuota."}, 413)
        if not write and (path == "/" or path.startswith("/multidiscipline/") or path in PHYSICS_HOST_ROUTES):
            self.started = time.monotonic()
            try:
                if path in PHYSICS_HOST_ROUTES:
                    name = PHYSICS_HOST_ROUTES[path]
                    data = physics_host_asset(name)
                else:
                    name = "index.html" if path == "/" else path.removeprefix("/multidiscipline/")
                    data = public_asset(name)
            except KeyError:
                return self.response({"error": "Risorsa non trovata."}, 404)
            return self.response(data, mime=mimetypes.guess_type(name)[0] or "application/octet-stream")
        return super().dispatch_officina(write)

    def authorized_request(self, path, data, write, token, mutable):
        if write and path == "/api/v1/mathematics/compare":
            return compare(data)
        return super().authorized_request(path, data, write, token, mutable)

    def route(self, db, user, parts, data, post, token):
        reviewed_order = post and parts == ["api", "orders"] and "reviewedOffer" in data
        personal_write = post and (
            (parts[:3] == ["api", "v1", "disciplines"] and parts[-1] in ("events", "context"))
            or (parts[:3] == ["api", "v1", "resource-cases"] and parts[3:] != ["validate"])
            or parts in (["api", "orders"], ["api", "read"]))
        scope = self.headers.get("X-Officina-Session") if personal_write else None
        if reviewed_order or scope is not None:
            store.need_user(user)
            store.require(scope and hmac.compare_digest(scope.encode(), draft_scope(token).encode()),
                          "L’accesso è cambiato. Riapri la pagina prima di salvare.", 409)
        if post and parts == ["api", "read"] and "version" in data:
            # The Core checks access and selects the live edition inside this transaction.
            # A mismatch rolls back its write, retaining any previous reading receipt.
            result = super().route(db, user, parts, data, post, token)
            saved = db.execute("SELECT v FROM reads WHERE user=? AND id=?", (user["id"], data["id"])).fetchone()
            store.require(type(data["version"]) is int and saved[0] == data["version"],
                          "L’edizione è cambiata. Riapri il materiale prima di segnare la lettura.", 409)
            return result
        if parts[:3] == ["api", "v1", "resource-cases"]:
            return resource_cases.route(db, user, parts[3:], data, post)
        if not post and parts == ["figures", "C1-aree.svg"] and urlparse(self.path).query == "lettura=grande":
            # Ask the Core for the authorised original before changing the typography.
            raw, mime, headers = super().route(db, user, parts, data, post, token)
            labels = b"""<style>
              text { font-size: 29px }
              text:nth-of-type(2) { transform: translateX(108px) }
              text[text-anchor="middle"] { transform: translateY(14px) }
            </style>"""
            return raw.replace(b"</svg>", labels + b"</svg>"), mime, headers
        if parts[:3] == ["api", "v1", "disciplines"]:
            local = os.environ.get("ASTRA_HOSTED") != "1" and self.server.server_address[0] in ("127.0.0.1", "::1")
            return study.route(db, user, parts[3:], data, post, local)
        if not post and len(parts) == 4 and parts[:3] == ["api", "v1", "schemas"] and parts[3] in (
                "disciplines-v1.schema.json", "resource-cases-v1.schema.json"):
            return json.loads((CONTRACTS / parts[3]).read_bytes())
        if not post and parts == ["api", "v1", "openapi.json"]:
            result = super().route(db, user, parts, data, post, token)
            for name in ("paths.json", "resource-case-paths.json"):
                paths = json.loads((CONTRACTS / name).read_bytes())
                if result["paths"].keys() & paths.keys():
                    raise ValueError("Un percorso OpenAPI è già registrato dal runtime composto.")
                result["paths"].update(paths)
            return result
        if not post and len(parts) == 3 and parts[0] == "download" and hosted.enabled():
            from server.printing import fingerprint

            # Use the native route for entitlement, availability and response
            # headers. For an exact packaged edition, prefer the release bytes
            # to a worker-generated copy of the same edition.
            raw, mime, headers = super().route(db, user, parts, data, post, token)
            course, book = parts[1:]
            bundle = store.ROOT / "materials" / f"{course}-{book}.pdf"
            marker = bundle.with_suffix(".stamp")
            if (bundle.is_file() and marker.is_file()
                    and marker.read_text().strip() == fingerprint(store.published(db), course, book)):
                raw = bundle.read_bytes()
            return raw, mime, headers
        if not post and len(parts) == 3 and parts[:2] == ["api", "course"]:
            configuration = store.config(db)
            if parts[2].startswith("D~"):
                course = next((c for c in editions.sale_courses(db) if c["id"] == parts[2]), None)
                store.require(course, "Percorso non trovato.", 404)
                result = {"course": course, "items": [], "preview": [], "activities": [],
                          "owned": store.entitled(db, user, [course], parts[2]), "offers": commerce.offers(db, parts[2]),
                          "terms": configuration.get("terms", "")}
            else:
                result = super().route(db, user, parts, data, post, token)
            result["mode"] = configuration.get("mode", "verifica")
            return result
        if post and parts == ["api", "orders"]:
            # A browser tab opened before deployment may still submit the older form.
            # Fetch metadata/referrer identify that UI path, not the user's identity.
            if not reviewed_order and (self.headers.get("Sec-Fetch-Mode") or self.headers.get("Referer")):
                raise store.Problem("Il checkout è stato aggiornato. Ricarica la pagina e rileggi l’offerta.", 409)
            previous = None
            if reviewed_order:
                reviewed = data["reviewedOffer"]
                course, offer = data.get("course"), data.get("offer", "digitale")
                store.require(isinstance(reviewed, dict) and reviewed.get("mode") in ("reale", "verifica")
                              and isinstance(course, str) and isinstance(offer, str), "Riepilogo non valido.")
                previous = SQLiteOrders(db).existing(user["id"], course, offer, reviewed["mode"])
            if isinstance(data.get("course"), str) and data["course"].startswith("D~"):
                order = orders.create(DisciplineOrders(db), user, editions.sale_courses(db), data)
            else:
                order = super().route(db, user, parts, data, post, token)
            # Compare the receipt inside the original transaction. A mismatch rolls back
            # both the new order and its audit event. Older clients omit reviewedOffer.
            if reviewed_order:
                snapshot = order["snapshot"]
                actual = {"mode": order["mode"], "cents": order["cents"], "title": snapshot["courseTitle"],
                          "label": snapshot["label"], "description": snapshot.get("description", ""),
                          "terms": snapshot.get("terms", "") if order["mode"] == "reale" else ""}
                if reviewed != actual and previous and previous["id"] == order["id"]:
                    message = ("Hai già un ordine in attesa con condizioni diverse. Puoi consultarlo "
                               "nel tuo studio e annullarlo prima di accettare la nuova offerta."
                               if order["state"] == "in attesa" else
                               "Hai già un ordine confermato con condizioni diverse. Trovi la ricevuta nel tuo studio.")
                    raise store.Problem(message, 409)
                store.require(reviewed == actual, "Il riepilogo è cambiato. Ricarica la pagina per rivedere l’offerta.", 409)
            return order
        return super().route(db, user, parts, data, post, token)

    def author(self, db, user, parts, data, post):
        if parts == ["commerce"]:
            if post:
                return orders.update(DisciplineOrders(db), user, data)
            result = super().author(db, user, parts, data, post)
            result["disciplineCourses"] = editions.sale_courses(db)
            return result
        return super().author(db, user, parts, data, post)
