#!/usr/bin/env python3
"""Run the didactic-review consumer with the original Core and isolated local data.

This launcher never selects a hosted backend, imports production data, creates
credentials, changes access policy or publishes an editorial draft.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import webbrowser
from http.server import ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[1]
MARKER = "cric-didactic-review-preview.json"
KIND = "cric.didactic-review-preview/1"


def preview_directory(path: Path) -> Path:
    path = path.expanduser().resolve()
    if path.exists():
        if not path.is_dir():
            raise ValueError("La cartella di prova non è una directory.")
        marker = path / MARKER
        if any(path.iterdir()) and not marker.is_file():
            raise ValueError("La cartella contiene già dati e non è identificata come preview CRIC. Scegli una cartella vuota.")
        if marker.is_file():
            try:
                value = json.loads(marker.read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                raise ValueError("Identificazione della cartella di prova non leggibile.") from exc
            if value != {"kind": KIND, "production": False}:
                raise ValueError("La cartella non appartiene a questa preview. Nessun dato modificato.")
    else:
        path.mkdir(parents=True, mode=0o700)
    marker = path / MARKER
    if not marker.exists():
        marker.write_text(json.dumps({"kind": KIND, "production": False}, indent=2) + "\n", encoding="utf-8")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Preview didattica CRIC: Core originale e quaderno sintetico separato.")
    parser.add_argument("--host", default="127.0.0.1", help="Interfaccia locale; usare 0.0.0.0 soltanto per un ambiente preview configurato.")
    parser.add_argument("--port", type=int, default=4173)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "var" / "revisione-didattica-20261204")
    parser.add_argument("--open", action="store_true", help="Apre la preview nel browser di questo computer.")
    parser.add_argument("--check", action="store_true", help="Verifica isolamento e modalità, senza avviare un server.")
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("Porta non valida.")
    try:
        data = preview_directory(args.data_dir)
    except (OSError, ValueError) as exc:
        parser.exit(2, str(exc) + "\n")
    # Explicitly ignore installation/hosting values inherited from the shell.
    # No credential value is read, written or printed by this launcher.
    os.environ["ASTRA_DATA"] = str(data)
    os.environ["ASTRA_HOSTED"] = "0"
    os.environ["ASTRA_HTTPS"] = "0"
    sys.path.insert(0, str(ROOT))
    from server import store
    from multidiscipline.web import Handler

    store.initialize()
    with store.connect() as db:
        mode = store.config(db).get("mode", "verifica")
    if mode != "verifica":
        parser.exit(2, "Questa cartella non è più in modalità verifica. Nessun server avviato; scegli una nuova cartella vuota.\n")
    if args.check:
        print(json.dumps({"preview": KIND, "backend": "local-sqlite", "mode": mode,
                          "data": str(data), "production": False}, ensure_ascii=False))
        return
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    host = "127.0.0.1" if args.host in ("0.0.0.0", "::") else args.host
    url = f"http://{host}:{server.server_port}/revisione/index.html"
    print("CRIC · preview didattica: " + url, flush=True)
    print("Dati sintetici separati · modalità verifica · nessun pagamento. Usa «Apri il quaderno di prova» nella pagina.", flush=True)
    if args.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
