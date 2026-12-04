"""python3 prova-consegna.py /percorso/officina-di-fisica /cartella/ricevuta-core.json"""

import argparse
import concurrent.futures
import hashlib
import http.client
from http.cookiejar import CookieJar
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
import threading
import time
from urllib import error, request


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("app", type=Path)
    cli.add_argument("receipt", type=Path)
    args = cli.parse_args()
    app = args.app.resolve()
    sys.path.insert(0, str(app))
    repo = subprocess.check_output(["git", "-C", str(app), "rev-parse", "HEAD"], text=True).strip()
    dirty = subprocess.check_output(
        ["git", "-C", str(app), "status", "--porcelain", "--", "."], text=True
    ).splitlines()
    with tempfile.TemporaryDirectory(prefix="cric-f5-consegne-") as archive:
        os.environ["ASTRA_DATA"] = archive
        os.environ["ASTRA_HOSTED"] = "0"
        from multidiscipline.web import Handler
        from server import store
        from server.domain.identity import encode

        store.initialize()
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        host = "http://127.0.0.1:" + str(server.server_port)
        report = {
            "sha": repo,
            "modificheLocaliProdotto": dirty,
            "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "motore": "multidiscipline.web.Handler con server.store e SQLite separato",
            "eventi": [],
        }
        prefix = "/api/v1/resource-cases/"
        start = time.monotonic()

        def event(what, **data):
            report["eventi"].append(
                {"evento": what, "msDallAvvio": round((time.monotonic() - start) * 1000), **data}
            )

        def client():
            return request.build_opener(request.HTTPCookieProcessor(CookieJar()))

        def call(client, path, body=None, expect=200, target=host, scope=None):
            data = None if body is None else json.dumps(body).encode()
            headers = {"Content-Type": "application/json", "X-Astra-Request": "1"}
            if scope:
                headers["X-Officina-Session"] = scope
            req = request.Request(target + path, data=data, headers=headers)
            try:
                resp = client.open(req, timeout=15)
            except error.HTTPError as failure:
                resp = failure
            with resp:
                response = json.load(resp)
                assert resp.status == expect, (path, resp.status, expect, response)
                return response

        def account():
            email = "f5-" + secrets.token_hex(8) + "@example.invalid"
            password = secrets.token_hex(15)
            c = client()
            call(c, "/api/register", {"email": email, "password": password})
            state = call(c, "/api/state")
            return c, email, password, state["user"]["id"], state["draftSession"]

        with store.connect() as db:
            db.execute(
                "UPDATE settings SET value=? WHERE key='commerce'",
                (encode(dict(store.config(db), mode="reale")),),
            )
        tutor, _, _, tutor_id, tutor_scope = account()
        pupil, address, password, pupil_id, _ = account()
        foreign, _, _, _, _ = account()
        nobody = client()
        with store.connect() as db:
            for uid, course in [(tutor_id, "C2"), (pupil_id, "C6")]:
                db.execute("INSERT INTO access VALUES(?,?,'reale')", (uid, course))

        def counts():
            with store.connect() as db:
                return {
                    t: db.execute("SELECT COUNT(*) FROM " + t).fetchone()[0]
                    for t in ["reads", "attempts", "lab_events", "exposed"]
                }

        before = counts()
        spec = call(tutor, prefix + "spec/SIM-C2-L004-03")
        event(
            "spec.pubblicata", risorsa=spec["resource"], modello=spec["model"], mezzo=spec["medium"]
        )
        canonical = spec["initialCase"]
        rejected = []
        for label, change, status in (
            ("densità fuori passo", {"parameters": {"x": 901, "volume": 450}}, 400),
            ("volume nullo", {"parameters": {"x": 900, "volume": 0}}, 400),
            ("numero non finito", {"parameters": {"x": float("nan"), "volume": 450}}, 400),
            ("tempo in equilibrio statico", {"time": 0.1}, 400),
            ("vista estranea", {"view": "table"}, 400),
            ("altro modello", {"model": {**spec["model"], "sha256": "0" * 64}}, 409),
        ):
            call(tutor, prefix + "validate", {"case": {**canonical, **change}}, expect=status)
            rejected.append({"caso": label, "HTTP": status})
        event("invarianti del caso", esiti=rejected)
        ids = []
        for x in (900, 800):
            payload = dict(spec["initialCase"], parameters={"x": x, "volume": 450}, view="diagram")
            saved = call(
                tutor,
                prefix + "cases",
                {
                    "title": "TITOLO RISERVATO " + str(x),
                    "note": "NOTA DEL TUTOR",
                    "case": payload,
                    "requestId": "case-" + str(x),
                },
                scope=tutor_scope,
            )
            ids.append(saved["id"])
        tube = call(nobody, prefix + "spec/LAB3D-04")
        tube_case = dict(
            tube["initialCase"],
            parameters={**tube["initialCase"]["parameters"], "r": 2.3, "mode": "flow", "flow": 1.7},
            view="side",
            time=0.17,
        )
        old = call(
            tutor,
            prefix + "cases",
            {"title": "Tubo, prova tecnica", "case": tube_case, "requestId": "tube-legacy"},
            scope=tutor_scope,
        )
        assert call(tutor, prefix + "cases/" + old["id"])["case"] == tube_case
        bad_model = dict(tube_case, model={**tube_case["model"], "sha256": "f" * 64})
        call(tutor, prefix + "validate", {"case": bad_model}, expect=409)
        neutral = call(
            tutor,
            prefix + "cases",
            {
                "title": "Galleggiamento, prova tecnica",
                "case": spec["initialCase"],
                "requestId": "float-legacy",
            },
            scope=tutor_scope,
        )
        legacy = call(
            tutor,
            prefix + "collections",
            {
                "caseIds": [old["id"], neutral["id"]],
                "title": "Due strumenti",
                "note": "Indicazione condivisa volontariamente",
                "requestId": "mixed-legacy",
            },
            scope=tutor_scope,
        )
        legacy_path = prefix + "collections/" + legacy["id"] + "/share"
        shared = call(
            tutor, legacy_path, {"revision": legacy["revision"], "shared": True}, scope=tutor_scope
        )
        link = prefix + "shared/" + shared["shareToken"]
        an = call(nobody, link)
        named = call(pupil, link)
        assert [x["available"] for x in an["cases"]] == [True, False]
        assert [x["case"] for x in named["cases"]] == [tube_case, spec["initialCase"]]
        assert (
            "note" not in named["cases"][0]
            and named["note"] == "Indicazione condivisa volontariamente"
        )
        call(
            tutor, legacy_path, {"revision": shared["revision"], "shared": False}, scope=tutor_scope
        )
        call(pupil, link, expect=404)
        event(
            "compatibilità storica e raccolta mista",
            risorsaTubo=tube["resource"],
            modelloTubo=tube["model"],
            parametriTubo=tube_case["parameters"],
            tempoTubo=tube_case["time"],
            vistaTubo=tube_case["view"],
            autorizzato=[x["resource"]["id"] for x in named["cases"]],
            anonimoDisponibili=[True, False],
            modelloTuboIncompatibile=409,
            linkRevocato=404,
        )
        collection = call(
            tutor,
            prefix + "collections",
            {
                "caseIds": ids,
                "title": "RACCOLTA RISERVATA",
                "note": "NOTA INTERNA",
                "requestId": "collection-450",
            },
            scope=tutor_scope,
        )
        assert not collection["shared"]
        assert call(pupil, prefix + "deliveries")["received"] == []
        cmd = {
            "requestId": "consegna-450-1",
            "revision": collection["revision"],
            "recipient": address,
            "instruction": "Confronta i volumi emersi a 900 e 800 kg/m³.",
        }
        path = prefix + "collections/" + collection["id"] + "/deliver"
        call(tutor, path, cmd, scope="sessione-precedente-sintetica", expect=409)
        call(
            tutor,
            path,
            {**cmd, "revision": collection["revision"] + 1},
            scope=tutor_scope,
            expect=409,
        )
        assert call(tutor, prefix + "deliveries")["sent"] == []
        event(
            "identità e revisione della consegna",
            sessioneSostituita=409,
            revisioneStantia=409,
            ricevutePrimaDelComando=0,
        )
        captured = {}

        class DropOnce(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_POST(self):
                assert self.path == path
                content = self.rfile.read(int(self.headers["Content-Length"]))
                conn = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=10)
                headers = {
                    k: self.headers[k]
                    for k in ["Cookie", "Content-Type", "X-Astra-Request", "X-Officina-Session"]
                }
                conn.request("POST", path, body=content, headers=headers)
                res = conn.getresponse()
                wire = res.read()
                captured.update(
                    status=res.status,
                    receipt=json.loads(wire),
                    sha256=hashlib.sha256(wire).hexdigest(),
                )
                conn.close()
                self.connection.shutdown(socket.SHUT_RDWR)
                self.close_connection = True

        relay = ThreadingHTTPServer(("127.0.0.1", 0), DropOnce)
        threading.Thread(target=relay.serve_forever, daemon=True).start()
        try:
            try:
                call(
                    tutor,
                    path,
                    cmd,
                    target="http://127.0.0.1:" + str(relay.server_port),
                    scope=tutor_scope,
                )
            except http.client.RemoteDisconnected:
                pass
            else:
                raise AssertionError("La risposta originale è arrivata al client.")
        finally:
            relay.shutdown()
            relay.server_close()
        assert captured["status"] == 200
        rid = captured["receipt"]["id"]
        with store.connect() as db:
            assert (
                db.execute(
                    "SELECT COUNT(*) FROM resource_collection_deliveries WHERE id=?", (rid,)
                ).fetchone()[0]
                == 1
            )
        event(
            "conferma HTTP autentica trattenuta e connessione chiusa",
            httpCore=200,
            esitoClient="RemoteDisconnected",
            ricevuta=rid,
            improntaRisposta=captured["sha256"],
            righeCorePrimaDelReinvio=1,
        )
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            retried = list(pool.map(lambda _: call(tutor, path, cmd, scope=tutor_scope), range(4)))
        assert all(r == captured["receipt"] for r in retried)
        call(tutor, path, {**cmd, "instruction": "Altra istruzione"}, scope=tutor_scope, expect=409)
        event(
            "quattro reinvii concorrenti",
            ricevuteDistinte=len({r["id"] for r in retried}),
            stessaConferma=True,
        )
        end = prefix + "deliveries/" + rid
        call(pupil, end + "/revoke", {}, expect=404)
        call(nobody, end, expect=401)
        call(foreign, end, expect=404)
        public = call(pupil, end)
        assert "TITOLO RISERVATO" not in encode(public) and "NOTA DEL TUTOR" not in encode(public)
        assert (
            "RACCOLTA RISERVATA" not in encode(public)
            and "NOTA INTERNA" not in encode(public)
            and address not in encode(public)
        )
        assert [x["case"]["parameters"] for x in public["cases"]] == [
            {"volume": 450, "x": 900},
            {"volume": 450, "x": 800},
        ]
        event(
            "secondo account con diritto C6",
            caso=public["cases"][0]["case"],
            precedente=public["cases"][1]["case"],
            istruzione=public["instruction"],
            campiCasi=list(public["cases"][0]),
            estraneo=404,
            anonimo=401,
        )
        call(pupil, "/api/logout", {})
        call(pupil, end, expect=401)
        fresh = client()
        call(fresh, "/api/login", {"email": address, "password": password})
        assert call(fresh, end) == public
        store.initialize()
        assert call(fresh, end) == public
        event("nuova login e riapertura archivio", stessoDocumento=True)
        with store.connect() as db:
            db.execute("DELETE FROM access WHERE user=?", (pupil_id,))
        call(fresh, end, expect=403)
        assert call(fresh, prefix + "deliveries")["received"] == []
        with store.connect() as db:
            db.execute("INSERT INTO access VALUES(?,'C2','reale')", (pupil_id,))
            record = store.record(db, "SIM-C2-L004-03")
            ordinal = record["version"] + 1
            db.execute(
                "INSERT INTO versions VALUES(?,?,?,?,?)",
                (record["id"], ordinal, encode(dict(record, version=ordinal)), "test", 19),
            )
            db.execute("UPDATE heads SET live=? WHERE id=?", (ordinal, record["id"]))
        call(fresh, end, expect=409)
        assert call(tutor, path, cmd, scope=tutor_scope)["id"] == rid
        event(
            "revoca corso e sostituzione edizione nel solo archivio sintetico",
            revocaCorso=403,
            cambioEdizione=409,
            ricevutaOriginale=rid,
        )
        with store.connect() as db:
            db.execute("UPDATE heads SET live=? WHERE id=?", (record["version"], record["id"]))
        assert call(fresh, end) == public
        revoked = call(tutor, end + "/revoke", {}, scope=tutor_scope)
        assert revoked["revoked"] and call(tutor, end + "/revoke", {}, scope=tutor_scope) == revoked
        assert call(tutor, path, cmd, scope=tutor_scope) == revoked
        call(fresh, end, expect=404)
        with store.connect() as db:
            n = db.execute("SELECT COUNT(*) FROM resource_collection_deliveries").fetchone()[0]
        assert n == 1 and counts() == before
        event(
            "revoca nominativa e unicità durevole",
            destinatario=404,
            righeConsegna=n,
            prima=before,
            dopo=counts(),
        )
        server.shutdown()
        server.server_close()
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
        print(repo, len(report["eventi"]), "esiti HTTP conservati")


if __name__ == "__main__":
    main()
