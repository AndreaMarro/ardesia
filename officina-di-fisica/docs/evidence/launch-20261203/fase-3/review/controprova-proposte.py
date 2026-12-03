#!/usr/bin/env python3
"""Verifica geometrie, metadati e import in un archivio Fisica sintetico locale."""
import argparse
import base64
import copy
import hashlib
import json
import os
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from fractions import Fraction as F
from pathlib import Path

sys.dont_write_bytecode = True
NS = "{http://www.w3.org/2000/svg}"
CAMPI_IDENTITA = ("id", "kind", "course", "skill", "prerequisites", "family", "section", "order", "title", "difficulty")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def confronto_figure(lotti):
    raw = {}
    for lotto in lotti:
        for asset in lotto["assets"]:
            dati = base64.b64decode(asset["data"], validate=True)
            assert digest(dati) == asset["id"]
            raw["/asset/" + asset["id"]] = ET.fromstring(dati)
    risultati = {}
    for record in [r for lotto in lotti for r in lotto["records"]]:
        figure = [(raw[b["src"]], b["text"]) for b in record["blocks"] if b["type"] == "figure"]
        for fig, alt in figure:
            assert len(alt) > 40 and fig.find(NS + "desc") is not None
        if record["id"] == "C2-E007":
            (fig, alt), = figure
            prismi = [fig.find(f".//*[@id='prisma{rho}']") for rho in [800, 900]]
            pelo = fig.find(".//*[@id='superficie']")
            x1, livello, x2 = map(int, re.fullmatch(r"M(\d+) (\d+)H(\d+)", pelo.get("d")).groups())
            misure = []
            for i, prisma in enumerate(prismi):
                x, y, w, h = [int(prisma.get(k)) for k in ("x", "y", "width", "height")]
                assert x1 <= x < x + w <= x2 and y < livello < y + h
                assert h == int(prismi[0].get("height")) and w == int(prismi[0].get("width"))
                frazione = F(y + h - livello, h)
                assert frazione == [F(4, 5), F(9, 10)][i]
                # Ricostruire le quote delle nove tacche interne dai comandi reali.
                d, = [el.get("d") for el in fig.iter(NS + "path") if el.get("d", "").startswith(f"M{x} ")]
                prima = int(re.match(r"M\d+ (\d+)h7", d).group(1))
                tacche = [prima]
                for dy in re.findall(r"m-7 (\d+)h7", d):
                    tacche.append(tacche[-1] + int(dy))
                assert tacche == [y + h * n // 10 for n in range(1, 10)]
                misure.append({"densita": [800, 900][i], "y_superiore": y, "y_pelo": livello,
                               "y_inferiore": y + h, "rapporto": str(frazione), "tacche": tacche})
            assert all(word in alt for word in ("800", "900", "kg/m³", "due", "uno"))
            risultati[record["id"]] = misure
        elif record["id"] == "C3-E003":
            (fig, alt), = figure
            barre = [fig.find(f".//*[@id='stato{v}']") for v in "ABC"]
            assert len({r.get("x") for r in barre}) == 1
            larghezze = [int(r.get("width")) for r in barre]
            frazioni = [F(n, larghezze[0]) for n in larghezze]
            assert frazioni == [1, F(1, 2), F(6, 5)]
            assert all(word in alt for word in ("100 kPa", "200 kPa", "300 K", "360 K", "metà", "1,20"))
            risultati[record["id"]] = {"x_zero": int(barre[0].get("x")), "larghezze": larghezze,
                                      "rapporti": [str(f) for f in frazioni]}
        else:
            (sezioni, alt1), (curva, alt2) = figure
            raggi = [int(el.get("r")) for el in sezioni.iter(NS + "circle") if int(el.get("r")) > 3]
            assert F(*raggi) == F(3, 2)
            # Leggo gli assi da tacche ed etichette; il grafico occupa x=63..337,
            # y=277..75, per x fisico 0,5..1,5 e y fisico 0..16.
            def decodifica(x, y):
                return .5 + (x - 63) / (337 - 63), (277 - y) * 16 / (277 - 75)
            griglia = list(curva.iter(NS + "line"))
            assert any(r.get("y1") == "277.0" and r.get("x1") == "63" for r in griglia)
            assert any(r.get("y1") == "75.0" and r.get("x2") == "337" for r in griglia)
            coords = [tuple(map(float, s.split(","))) for s in curva.find(NS + "polyline").get("points").split()]
            punti = [decodifica(x, y) for x, y in coords]
            assert len(punti) == 201 and all(a[0] < b[0] and a[1] > b[1] for a, b in zip(punti, punti[1:]))
            massimo = max(abs(y - x ** -4) for x, y in punti)
            assert massimo < 1e-6
            marcati = [decodifica(float(el.get("cx")), float(el.get("cy"))) for el in curva.iter(NS + "circle")]
            attesi = [(2 / 3, 81 / 16), (1, 1)]
            assert all(abs(a - b) < 1e-12 for p, q in zip(marcati, attesi) for a, b in zip(p, q))
            assert len(marcati) == 2 and "3 mm" in alt1 and "2 mm" in alt1 and "81/16" in alt2
            risultati[record["id"]] = {"raggi_disegnati": raggi, "punti_curva": len(punti),
                                       "max_scarto_y_adimensionale": massimo, "punti_marcati": marcati}
    return risultati


def controlla_import(lotti, app, tempdir):
    os.environ.update(ASTRA_DATA=str(tempdir), ASTRA_HOSTED="0", ASTRA_HTTPS="0")
    sys.path.insert(0, str(app))
    from server.editor import imported
    from server.store import connect, initialize
    initialize()
    ids = [row["id"] for lotto in lotti for row in lotto["records"]]
    def stato(db):
        return {key: list(db.execute("SELECT live,draft FROM heads WHERE id=?", (key,)).fetchone()) for key in ids}
    def live(db):
        records = db.execute("SELECT payload FROM versions JOIN heads USING(id) WHERE v=live ORDER BY id")
        return digest(json.dumps([r[0] for r in records], ensure_ascii=False).encode())
    with connect() as db:
        iniziale = stato(db)
        assert all(x == [1, None] for x in iniziale.values())
        h0 = live(db)
        identity = {}
        for lotto in lotti:
            for p in lotto["records"]:
                v1 = json.loads(db.execute("SELECT payload FROM versions WHERE id=? AND v=1", (p["id"],)).fetchone()[0])
                assert p["baseVersion"] == v1["version"] == 1
                assert all(p[k] == v1[k] for k in CAMPI_IDENTITA)
                if p["id"] == "C2-Q071":
                    assert p["answer"] == v1["answer"]
                identity[p["id"]] = {"base": 1, "tipo": p["kind"], "competenza": p["skill"], "famiglia": p["family"]}
        # Una riga con base errata in un lotto altrimenti valido blocca anche
        # l'altra. La controprova usa solo il database effimero.
        misto = copy.deepcopy(lotti[0])
        misto["records"][1]["baseVersion"] = 0
        negativo = imported(db, {"id": "owner"}, misto, True)
        assert not negativo["saved"] and len(negativo["errors"]) == 1
        assert stato(db) == iniziale and h0 == live(db)
        for lotto in lotti:
            pre = imported(db, {"id": "owner"}, lotto, False)
            assert pre["errors"] == [] and not pre["saved"]
            ok = imported(db, {"id": "owner"}, lotto, True)
            assert ok["errors"] == [] and ok["saved"]
        prima_ritento = stato(db)
        assert all(s == [1, 2] for s in prima_ritento.values())
        replica = imported(db, {"id": "owner"}, lotti[0], True)
        assert not replica["saved"] and len(replica["errors"]) == 2
        assert stato(db) == prima_ritento and h0 == live(db)
        return {"identita_confrontate": identity, "campi_stabili": list(CAMPI_IDENTITA),
                "misto_base_obsoleta": negativo, "ripetizione": replica, "prima_live_draft": iniziale,
                "dopo_live_draft": stato(db), "impronta_catalogo_live_prima_e_dopo": h0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runtime", type=Path)
    parser.add_argument("esempi", type=Path)
    parser.add_argument("pressione", type=Path)
    args = parser.parse_args()
    files = [args.esempi, args.pressione]
    lotti = [json.loads(p.read_bytes()) for p in files]
    out = {"sha256_lotti": {p.name: digest(p.read_bytes()) for p in files}, "geometrie": confronto_figure(lotti)}
    with tempfile.TemporaryDirectory() as temp:
        out["gate"] = controlla_import(lotti, args.runtime.resolve(), Path(temp))
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
