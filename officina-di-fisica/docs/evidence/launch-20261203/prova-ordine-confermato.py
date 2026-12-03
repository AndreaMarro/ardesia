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
    service = ThreadingHTTPServer(("127.0.0.1", 0), Quiet)
    threading.Thread(target=service.serve_forever, daemon=True).start()
    origin = "http://127.0.0.1:" + str(service.server_port)

    def browser():
        return build_opener(HTTPCookieProcessor(CookieJar()))

    def api(client, path, data=None, expected=200):
        headers = {"Content-Type": "application/json", "X-Astra-Request": "1"}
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
        return api(client, "/api/orders", payload, expected)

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
    first = student("order-lifecycle")
    another = student("other-account")
    checks = {}
    pending = create(first, "C2", "incontri", None)
    api(first, "/api/order/" + pending["id"], dict(action="cancel"))
    assert next(item for item in api(first,"/api/studio")["orders"] if item["id"] == pending["id"])["state"] == "annullato"
    checks["cancelPending"] = {"status":200,"state":"annullato"}

    order = create(first,"C2","digitale",None)
    order_route = "/api/order/" + order["id"]
    api(owner,order_route,dict(action="confirm",amount="1.00",verified=True))
    receipt = next(item for item in api(first,"/api/studio")["orders"] if item["id"] == order["id"])
    assert receipt["state"] == "confermato"
    api(first,"/api/item/C2-L008")
    before = registries()
    checks["confirmedCancellation"] = {}
    for who, client in [("student",first),("author",owner),("unrelatedStudent",another)]:
        expected = 404 if who == "unrelatedStudent" else 409
        api(client,order_route,dict(action="cancel"),expected)
        checks["confirmedCancellation"][who] = expected
    checks["unrecognisedActions"] = {}
    for action in ("recesso","withdraw","revoke","refund"):
        api(first,order_route,dict(action=action),403)
        api(owner,order_route,dict(action=action),400)
        checks["unrecognisedActions"][action] = {"student":403,"author":400}
    api(first,order_route,expected=404)
    assert registries() == before
    checks["blockedRequestsLeaveOrderAccessAuditUnchanged"] = True

    # In a disposable DB only, remove the separate entitlement and verify that
    # neither the receipt nor the money fields change. This is not a product action.
    uid=api(first,"/api/state")["user"]["id"]
    with store.connect() as db:
        db.execute("DELETE FROM access WHERE user=? AND course='C2' AND mode='verifica'",(uid,))
    api(first,"/api/item/C2-L008",expected=403)
    after = next(item for item in api(first,"/api/studio")["orders"] if item["id"] == order["id"])
    assert after == receipt
    checks["fixtureEntitlementRemoval"] = {"protectedMaterialHTTP":403,"confirmedReceiptUnchanged":True,
                                             "productRevocationOperation":False}
    print(json.dumps({"status":"PASS","head":"03b0681","checks":checks,"mode":"verifica, disposable fixture"},ensure_ascii=False,indent=2))
    service.shutdown()
    service.server_close()
