#!/usr/bin/env python3
"""GET/HEAD only, no cookies: record the two known public cover responses."""
import argparse
import datetime as dt
import hashlib
import json
import ssl
import urllib.error
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

import certifi

EXPECTED = "e8d4ae18e47a22903d85ce82c71a49369080754917c65b97b70436b5b04eb7ed"
URLS = (
    "https://quaderni-ardesia-cric.vercel.app/manuale/copertina.webp",
    "https://cric.studio/assets/copertina.webp",
)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, target):
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path)
    args = parser.parse_args()
    opener = urllib.request.build_opener(
        NoRedirect(), urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=certifi.where())))
    rows = []
    for url in URLS:
        for method in ("GET", "HEAD"):
            request = urllib.request.Request(url, method=method, headers={"User-Agent": "Cric-public-cover-readonly-review"})
            try:
                response = opener.open(request, timeout=30)
            except urllib.error.HTTPError as error:
                response = error
            with response:
                body = response.read(100000)
                rows.append({
                    "url": url, "method": method, "status": response.status,
                    "contentType": response.headers.get("Content-Type"),
                    "cacheControl": response.headers.get("Cache-Control"),
                    "contentTypeOptions": response.headers.get("X-Content-Type-Options"),
                    "bytes": len(body),
                    "bodySHA256": hashlib.sha256(body).hexdigest() if method == "GET" else None,
                    "webpMagic": body[:4] == b"RIFF" and body[8:12] == b"WEBP" if method == "GET" else None,
                })
    data = {
        "schema": "cric.public-cover-http-observation/v1",
        "recordedAt": dt.datetime.now(ZoneInfo("Europe/Rome")).isoformat(),
        "rows": rows,
        "sameExpectedCoverBytes": all(r["bodySHA256"] == EXPECTED for r in rows if r["method"] == "GET"),
        "scope": "Two existing public deployments, GET/HEAD only, no cookies or credentials; no deployment action.",
        "limits": "The landing is a separate static deployment. Its correct MIME demonstrates the same asset bytes can be served as image/webp; it is not an alternate endpoint inside Quaderni.",
    }
    args.report.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"sameExpectedCoverBytes": data["sameExpectedCoverBytes"],
                      "responses": [{"method": r["method"], "status": r["status"], "contentType": r["contentType"]} for r in rows]}))
    return 0 if data["sameExpectedCoverBytes"] and all(r["status"] == 200 for r in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
