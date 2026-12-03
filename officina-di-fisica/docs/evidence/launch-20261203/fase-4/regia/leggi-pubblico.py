"""Registra health e accessi anonimi ai sei corsi. Esegue soltanto richieste GET."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.request import Request, urlopen

host = "https://officina-di-fisica.vercel.app"
paths = [f"/api/course/C{i}" for i in range(1, 7)] + [
    f"/api/item/{item}" for item in ("C2-E001", "C1-E018", "C1-Q027", "C2-E007", "C3-E003")
] + ["/js/preferenze-lettura.js"]


def observe(path):
    request = Request(host + path, headers={"Accept": "application/json, */*", "Cache-Control": "no-cache",
                                             "User-Agent": "CRIC-F4-verifica"})
    try:
        with urlopen(request, timeout=25) as response:
            status = response.status
            body = response.read()
    except HTTPError as error:
        return {"status": error.code}
    if path == "/api/health":
        return json.loads(body)
    if path.startswith("/api/course/"):
        course = json.loads(body)
        return {"status": status, "mode": course["mode"], "owned": course["owned"], "offers": len(course["offers"])}
    if path.startswith("/api/item/"):
        item = json.loads(body)
        return {"status": status, "id": item["id"], "version": item["version"]}
    return {"status": status, "bytes": len(body), "sha256": sha256(body).hexdigest()}


if __name__ == "__main__":
    result = {"utc": datetime.now(timezone.utc).isoformat(), "host": host, "healthBefore": observe("/api/health")}
    with ThreadPoolExecutor(max_workers=4) as pool:
        result["guestGET"] = dict(zip(paths, pool.map(observe, paths)))
    result["healthAfter"] = observe("/api/health")
    Path(sys.argv[1]).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
