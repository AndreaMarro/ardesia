"""Run from the product package with PYTHONPATH=. and a fresh disposable SQLite fixture."""
import subprocess
from concurrent.futures import ThreadPoolExecutor
from http.cookiejar import CookieJar
from http.server import ThreadingHTTPServer
import hashlib
import json
import os
from pathlib import Path
import secrets
from tempfile import TemporaryDirectory
import threading
from urllib.error import HTTPError
from urllib.request import build_opener, HTTPCookieProcessor, Request

with TemporaryDirectory(prefix="cric-review-commerce-") as directory:
    os.environ["ASTRA_DATA"] = directory
    os.environ["ASTRA_HOSTED"] = "0"
    from server import store
    from multidiscipline import editions
    from multidiscipline.web import Handler

    class Quiet(Handler):
        def log_message(self, *_):
            pass

    store.initialize()
    ticket = secrets.token_urlsafe(24)
    with store.connect() as db:
        db.execute("INSERT INTO tickets VALUES(?,?)",
                   (hashlib.sha256(ticket.encode()).hexdigest(), store.NOW() + 180))
        catalog = Path.cwd() / "examples/discipline/catalog.json"
        editions.install(db, catalog, "published", True)
        discipline = editions.sale_courses(db)[0]["id"]
    service = ThreadingHTTPServer(("127.0.0.1", 0), Quiet)
    threading.Thread(target=service.serve_forever, daemon=True).start()
    origin = "http://127.0.0.1:" + str(service.server_port)

    def browser():
        return build_opener(HTTPCookieProcessor(CookieJar()))

    def api(client, path, data=None, expected=200, scope=None):
        headers = {"Content-Type": "application/json", "X-Astra-Request": "1"}
        if scope is not None:
            headers["X-Officina-Session"] = scope
        request = Request(origin + path, data=json.dumps(data).encode() if data is not None else None, headers=headers)
        try:
            with client.open(request, timeout=10) as response:
                status, payload = response.status, json.load(response)
        except HTTPError as exc:
            status, payload = exc.code, json.loads(exc.read())
        assert status == expected, (path, status, expected, payload.get("error"))
        return payload

    def snapshot(client, key, offer):
        data = api(client, "/api/course/" + key)
        proposal = next(item for item in data["offers"] if item["key"] == offer)
        return dict(mode=data["mode"], cents=proposal["cents"], title=data["course"]["title"],
                    label=proposal["label"], description=proposal["description"],
                    terms=data["terms"] if data["mode"] == "reale" else "")

    def create(client, key, offer, reviewed, expected=200):
        payload = dict(course=key, offer=offer, accepted=True)
        if reviewed is not None:
            payload["reviewedOffer"] = reviewed
        scope = api(client, "/api/state")["draftSession"] if reviewed is not None else None
        return api(client, "/api/orders", payload, expected, scope)

    def registries():
        with store.connect() as db:
            select = lambda name: [tuple(row) for row in db.execute("SELECT * FROM " + name + " ORDER BY rowid")]
            return {name: select(name) for name in ("orders", "access", "audit")}

    def student(name, existing=False):
        client = browser()
        api(client, "/api/login" if existing else "/api/register",
            dict(email=name + "@example.test", password="fixture-synthetic-access"))
        return client

    owner = browser()
    api(owner, "/api/owner", {"ticket": ticket})
    first, second = student("same"), student("same", existing=True)
    distinct = student("distinct")
    checks = []

    old = snapshot(first, "C2", "combinata")
    before = registries()
    assert "cambiato" in api(first, "/api/orders", {"course":"C2", "offer":"combinata", "accepted":True, "reviewedOffer":old}, 409)["error"]
    assert registries() == before
    checks.append("Reviewed orders require the session that displayed the offer")
    with ThreadPoolExecutor(2) as pool:
        a, b = list(pool.map(lambda client: create(client, "C2", "combinata", old), [first, second]))
    after = registries()
    assert a["id"] == b["id"] and a["mode"] == "verifica"
    assert len(after["orders"]) == len(before["orders"]) + 1
    assert len(after["audit"]) == len(before["audit"]) + 1
    checks.append("Two sessions concurrently submitting the same verification quote reuse one durable order and one audit event")

    configuration = dict(mode="reale", holder="Collaudo locale",
                         iban="IT78X0000000000000000000000", terms="Prima versione dei termini della fixture.",
                         reference="Collaudo {ordine}",
                         prices={"C2|combinata":"39.00", "C2|incontri":"21.00", discipline + "|digitale":"12.00"},
                         descriptions={"C2|combinata":"Materiali e incontri della fixture.", "C2|incontri":"Soltanto incontri della fixture."})
    api(owner, "/api/author/commerce", configuration)
    before = registries()
    create(first, "C2", "combinata", old, 409)
    assert registries() == before
    stale = snapshot(first, "C2", "combinata")
    order = create(first, "C2", "combinata", stale)
    assert order["mode"] == "reale" and order["cents"] == 3900 and order["id"] != a["id"]
    checks.append("A stale verification form cannot create a real order and rolls back both order and audit; a reviewed real offer creates a separate order")

    configuration["terms"] = "Seconda versione dei termini della fixture."
    configuration["prices"]["C2|combinata"] = "44.00"
    api(owner, "/api/author/commerce", configuration)
    before = registries()
    current = snapshot(first, "C2", "combinata")
    error = create(first, "C2", "combinata", current, 409)["error"]
    assert "ordine in attesa" in error and "annullarlo" in error
    assert current == snapshot(second, "C2", "combinata")
    assert create(second, "C2", "combinata", current, 409)["error"] == error
    assert create(first, "C2", "combinata", stale)["id"] == order["id"]
    receipt = next(item for item in api(first, "/api/studio")["orders"] if item["id"] == order["id"])
    assert receipt["snapshot"]["terms"] == stale["terms"]
    create(distinct, "C2", "combinata", stale, 409)
    assert registries() == before
    legacy = create(distinct, "C2", "combinata", None)
    assert legacy["cents"] == 4400 and legacy["snapshot"]["terms"] == current["terms"]
    checks.append("Historical clients still create the current offer and cannot see the previous student order; stale new quotes roll back while the stale retry of its own pending receipt stays idempotent")

    before = registries()
    assert api(first, "/api/course/C3")["offers"] == []
    create(first, "C3", "digitale", None, 409)
    assert registries() == before
    api(first, "/api/item/C2-L008", expected=403)
    api(first, "/api/order/" + order["id"], dict(action="confirm", verified=True, amount="39.00"), 403)
    api(owner, "/api/order/" + order["id"], dict(action="confirm", verified=True, amount="39.00"))
    api(first, "/api/item/C2-L008")
    api(first, "/api/item/C3-L02", expected=403)
    api(distinct, "/api/item/C2-L008", expected=403)
    checks.append("Closed offer creates no order. Confirmation is author-only and grants only the confirmed course to its owner at the receipt amount")

    digital = snapshot(first, discipline, "digitale")
    assert not api(first, "/api/course/" + discipline)["owned"]
    pack_key = discipline.split("~")[1]
    units_route = "/api/v1/disciplines/" + pack_key + "/units/tessere"
    api(first, units_route, expected=403)
    d_order = create(first, discipline, "digitale", digital)
    assert d_order["snapshot"]["courseTitle"] == digital["title"]
    api(owner, "/api/order/" + d_order["id"], dict(action="confirm", verified=True, amount="12.00"))
    assert api(first, "/api/course/" + discipline)["owned"]
    api(first, units_route)
    api(distinct, units_route, expected=403)
    checks.append("D~ offers keep the legacy handler, native quote guard, pending withholding, author confirmation and discipline access isolation")

    print(json.dumps({"status":"PASS","head":subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),"checks":checks,"pendingCurrentOfferConflictMessage":error,
                      "historicReceiptPreserved":True}, ensure_ascii=False, indent=2))
    service.shutdown()
    service.server_close()
