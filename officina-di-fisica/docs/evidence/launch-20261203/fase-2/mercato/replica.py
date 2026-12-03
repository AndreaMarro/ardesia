"""Prova solo su loopback. Eseguire con PYTHONPATH=<checkout>/officina-di-fisica."""
from datetime import datetime, timezone
from hashlib import sha256
from http.cookiejar import CookieJar
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import threading
from urllib.error import HTTPError
from urllib.request import build_opener, HTTPCookieProcessor, Request


def main():
    with tempfile.TemporaryDirectory(prefix="cric-f2-coorte-") as data:
        os.environ.update(ASTRA_DATA=data, ASTRA_HOSTED="0")
        from multidiscipline.web import Handler
        from server import store

        class Quiet(Handler):
            def log_message(self, *_):
                pass

        store.initialize()
        ticket = secrets.token_urlsafe(24)
        with store.connect() as db:
            db.execute("INSERT INTO tickets VALUES(?, ?)", (sha256(ticket.encode()).hexdigest(), store.NOW() + 180))
        with ThreadingHTTPServer(("127.0.0.1", 0), Quiet) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            origin = f"http://127.0.0.1:{server.server_port}"

            def api(client, path, body=None, scope=None, expected=200):
                headers = {"Content-Type": "application/json", "X-Astra-Request": "1"}
                if scope:
                    headers["X-Officina-Session"] = scope
                req = Request(origin + path, data=json.dumps(body).encode() if body is not None else None, headers=headers)
                try:
                    with client.open(req, timeout=15) as result:
                        status, payload = result.status, json.load(result)
                except HTTPError as exc:
                    status, payload = exc.code, json.loads(exc.read())
                assert status == expected, (status, expected, path, payload)
                return payload

            def user():
                return build_opener(HTTPCookieProcessor(CookieJar()))

            author, buyer = user(), user()
            api(author, "/api/owner", {"ticket": ticket})
            api(buyer, "/api/register", {"email": "studio-f2@example.test", "password": secrets.token_urlsafe(15)})
            scope = api(buyer, "/api/state")["draftSession"]

            def offer(description):
                api(author, "/api/author/commerce", {"mode": "verifica", "prices": {"C2|combinata": "1.00"}, "descriptions": {"C2|combinata": description}})
                d = api(buyer, "/api/course/C2")
                choice = next(o for o in d["offers"] if o["key"] == "combinata")
                assert d["mode"] == "verifica" and choice["description"] == description
                return {"course": "C2", "offer": "combinata", "accepted": True, "reviewedOffer": {
                    "mode": d["mode"], "cents": choice["cents"], "title": d["course"]["title"], "label": choice["label"], "description": description, "terms": ""}}

            a = offer("Gruppo di prova A, prima data fittizia")
            first = api(buyer, "/api/orders", a, scope)
            api(author, "/api/order/" + first["id"], {"action": "confirm", "amount": "1.00", "verified": True})
            again = api(buyer, "/api/orders", a, scope)
            original = api(buyer, "/api/studio")["orders"]
            assert first["id"] == again["id"] and len(original) == 1 and original[0]["state"] == "confermato"
            b = offer("Gruppo di prova B, seconda data fittizia")
            rejected = api(buyer, "/api/orders", b, scope, expected=409)
            after = api(buyer, "/api/studio")["orders"]
            assert after == original and after[0]["snapshot"]["description"] == a["reviewedOffer"]["description"]
            protected = api(buyer, "/api/item/C2-E007")
            assert protected
            server.shutdown()
        root = Path(store.__file__).resolve().parents[2]
        head = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
        print(json.dumps({"quandoUtc": datetime.now(timezone.utc).isoformat(), "prodotto": head, "ambiente": "loopback, SQLite temporaneo eliminato, modalità verifica, due identità sintetiche", "importi": "100 centesimi fittizi, nessun pagamento", "ripetizioneStesseCondizioni": {"http": 200, "stessoId": first['id'] == again['id']}, "replicaConDataDiversa": {"http": 409, "risposta": rejected.get('error'), "numeroRicevutePrima": len(original), "numeroRicevuteDopo": len(after), "ricevutaOriginariaIdentica": original == after, "E007AncoraAccessibileHttp": 200}, "limite": "Un utente, una variante, due date nella descrizione. Non verifica capacità, domanda, bonifico o coorti di altri utenti."}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
