#!/usr/bin/env python3
"""Controprova F3. Eseguire con Python 3 e il percorso di officina-di-fisica."""
import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from collections import Counter
from fractions import Fraction as F
from html.parser import HTMLParser
from math import degrees, hypot, atan2
from pathlib import Path

sys.dont_write_bytecode = True
SHA = "62d2c03791b9bfa782383f2d3f9b5d421749b690"
EDIZIONI = {
    "C1-Q027": 2, "C1-Q029": 1, "C2-E007": 1, "C2-Q034": 1,
    "C2-Q036": 1, "C2-Q039": 1, "C2-Q071": 1, "C3-E003": 1,
    "C4-Q091": 2, "C4-Q096": 1, "C5-Q039": 2, "C5-Q037": 1, "C6-AQ01": 1,
}


def impronta(dati):
    return hashlib.sha256(dati).hexdigest()


class ElementiSVG(HTMLParser):
    def __init__(self, sorgente):
        super().__init__()
        self.elementi = []
        self.feed(sorgente)

    def handle_starttag(self, tag, attrs):
        self.elementi.append((tag, dict(attrs)))

    def filtra(self, tag, **attributi):
        return [a for nome, a in self.elementi
                if nome == tag and all(a.get(k) == v for k, v in attributi.items())]

    def uno(self, tag, **attributi):
        trovato, = self.filtra(tag, **attributi)
        return trovato


def archimede():
    g = F(981, 100)
    m3_per_cm3 = F(1, 100) ** 3
    volume = 450 * m3_per_cm3
    acqua = 1000
    casi = []
    for densita, previsto in [(0, 0), (800, 360), (900, 405), (1000, 450), (1050, None)]:
        peso = g * volume * densita
        capacita = acqua * g * volume
        if peso > capacita:
            assert previsto is None
            casi.append({"rho_kg_m3": densita, "stato": "affonda senza sostegno",
                         "peso_N": float(peso), "spinta_massima_N": float(capacita)})
            continue
        immerso = peso / (acqua * g)
        emerso = volume - immerso
        assert immerso / m3_per_cm3 == previsto
        assert 0 <= immerso <= volume and emerso + immerso == volume
        assert acqua * g * immerso == peso
        casi.append({"rho_kg_m3": densita, "massa_kg": float(volume * densita),
                     "immerso_cm3": int(immerso / m3_per_cm3),
                     "emerso_cm3": int(emerso / m3_per_cm3),
                     "peso_N": float(peso), "spinta_N": float(acqua * g * immerso),
                     "frazione_immersa": str(immerso / volume)})
    f0, f1 = F(800, acqua), F(900, acqua)
    errato = g * (acqua * 90 * m3_per_cm3 - 800 * volume)
    assert errato == F("-2.6487")
    assert (f1 - f0) * 100 == 10 and (f1 / f0 - 1) * 100 == F("12.5")
    return {"g_m_s2": float(g), "volume_m3": float(volume), "casi": casi,
            "incremento_punti_percentuali": 10, "incremento_relativo_percento": 12.5,
            "spinta_meno_peso_N_se_360_emersi_a_800": float(errato)}


def gas():
    n, R = F("0.0200"), F("8.314")
    def stato(T, kPa):
        energia = n * R * T
        volume_m3 = energia / (1000 * kPa)
        volume_litri = volume_m3 * 1000
        assert kPa * volume_litri == energia
        return {"T_K": T, "p_assoluta_kPa": kPa, "pV_J": float(energia),
                "V_m3": float(volume_m3), "V_L": float(volume_litri)}
    isoT = [stato(300, p) for p in (100, 200)]
    isoP = [stato(T, 100) for T in (250, 300, 330, 360, 450)]
    assert F(str(isoT[0]["V_L"])) == F("0.49884")
    assert F(str(isoT[1]["V_L"])) == F("0.24942")
    for dati in isoP:
        assert F(str(dati["V_L"])) / F("0.49884") == F(dati["T_K"], 300)
    return {"n_mol": float(n), "R_J_mol_K_nella_edizione": float(R),
            "isoterma": isoT, "isobara": isoP}


def poiseuille(record, matches):
    # La resistenza idraulica è inversamente proporzionale alla quarta potenza
    # del raggio. I rapporti evitano arrotondamenti e cancellano L, eta e pi.
    r1, r2 = 3, 2
    resistenza = F(r1, r2) ** 4
    assert resistenza == F(81, 16)
    chiave = record["answer"]
    assert F(str(chiave["value"])) == resistenza and chiave["unit"] == ""
    tolleranza = F(str(chiave["tolerance"]))
    assert tolleranza == F(6, 1000)
    casi = {"5,0565": True, "5.0685": True, "5,0564999": False,
            "5.0685001": False, "5,06": True, "5.07": False, "5.0625": True,
            "81/16": False, "0.19753": False, "5.0625 Pa": False, "NaN": False}
    realmente = {value: matches(chiave, value) for value in casi}
    assert realmente == casi
    return {"rapporto_pressioni_a_Q_costante": str(resistenza),
            "rapporto_portate_a_delta_p_costante": str(1 / resistenza),
            "estremi_inclusi": [float(resistenza - tolleranza), float(resistenza + tolleranza)],
            "risposte_nel_correttore_reale": realmente}


def altre_prove(records, matches):
    normale_cos60 = F(1, 2)
    spazio = 3 * 4 + (-2) * 5
    accelerazione = F(1 - (-3), 2)
    phi_mWb = F("0.30") * F("0.020") * normale_cos60 * 1000
    flusso_iniziale = F("0.50") * F("0.010")
    fem_media = -(-flusso_iniziale - flusso_iniziale) / F("0.10")
    area_proiettata = 4 * normale_cos60
    E_per_impulso = 4 * F(2, 1000)
    portata_massica = 8 / (4000 * F("0.50"))
    chiavi = {"C1-Q027": spazio, "C1-Q029": accelerazione, "C2-Q036": 1000 * F("0.018") - 5,
              "C2-Q039": 60 / F("1.20"), "C4-Q091": phi_mWb, "C4-Q096": abs(fem_media),
              "C5-Q039": 5 * area_proiettata, "C5-Q037": E_per_impulso / F("0.010"),
              "C6-AQ01": portata_massica / 1000 * 10**6}
    for id_, valore in chiavi.items():
        risposta = records[id_]["answer"]
        assert F(str(risposta["value"])) == valore and matches(risposta, str(float(valore)))
    assert matches(records["C2-Q034"]["answer"], "Nell’olio")
    assert not matches(records["C2-Q034"]["answer"], "Nell’acqua")
    assert matches(records["C1-Q027"]["answer"], "2") and matches(records["C1-Q029"]["answer"], "2")
    return {"chiavi_con_unita": {k: [float(v), records[k]["answer"]["unit"]] for k, v in chiavi.items()},
            "C2-Q034": "Nell’olio", "C1_stessa_risposta_numerica_accettata_per_entrambi": True,
            "C4_flussi_iniziale_finale_Wb": [float(flusso_iniziale), float(-flusso_iniziale)],
            "C5_energia_per_impulso_J": float(E_per_impulso),
            "C6_portata_massica_kg_s": float(portata_massica)}


def geometrie(asset):
    # Estrarre le coordinate visibili. I numeri nel titolo o nella descrizione
    # di una figura da soli non verificano il disegno.
    def svg(nome):
        return ElementiSVG(asset("static/figures/" + nome).decode())
    spinta = svg("C2-spinta.svg")
    blocco = spinta.uno("rect", fill="#e5ccae")
    acqua = spinta.uno("rect", fill="#c8e3db")
    y, h = F(blocco["y"]), F(blocco["height"])
    frazione = (y + h - F(acqua["y"])) / h
    assert frazione == F(60, 94) and frazione != F(4, 5)
    aree = svg("C1-aree.svg")
    prima, seconda = [r for r in aree.filtra("rect") if "x" in r]
    assert F(prima["width"]) / F(seconda["width"]) == F(4, 5)
    assert F(prima["height"]) / F(seconda["height"]) == F(3, 2)
    assert F(prima["y"]) + F(prima["height"]) == F(seconda["y"])
    flusso = svg("C4-Q091-flusso-v2.svg")
    campo = flusso.uno("path", stroke="#086461", **{"stroke-width":"4"})["d"]
    x0, y0, x1, y1 = map(float, re.fullmatch(r"M(\d+) (\d+) L(\d+) (\d+)", campo).groups())
    proiettato = flusso.uno("path", stroke="#526962")["d"]
    assert proiettato == f"M{x0:g} {y1:g} H{x1:g}"
    dx, dy = x1 - x0, y0 - y1
    angolo = degrees(atan2(dx, dy))
    rapporto_flusso = dy / hypot(dx, dy)
    sensore = svg("C5-sensore-inclinato.svg")
    x0, y0, x1, y1 = map(float, re.findall(r"[\d.]+", sensore.uno("path", id="sensore")["d"]))
    _, a, b = map(float, re.findall(r"[\d.]+", sensore.uno("path", id="proiezione")["d"]))
    assert (a, b) == (y0, y1)
    rapporto_sensore = abs(b - a) / hypot(x1 - x0, y1 - y0)
    assert abs(angolo - 60) < 0.1 and abs(rapporto_flusso - .5) < .001
    assert abs(rapporto_sensore - .5) < .001
    return {"C2_altezza_immersa_su_totale": str(frazione), "C2_y_blocco_pelo_fondo": [int(y), int(F(acqua["y"])), int(y+h)],
            "C1_larghezze": [int(prima["width"]), int(seconda["width"])],
            "C1_altezze_con_segno": [int(prima["height"]), -int(seconda["height"])],
            "C4_angolo_con_normale_gradi": round(angolo, 6), "C4_componente_su_campo": round(rapporto_flusso, 6),
            "C5_proiezione_su_sensore": round(rapporto_sensore, 6)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runtime", type=Path)
    root = parser.parse_args().runtime.resolve()
    impronte = {}
    def asset(relativo):
        dati = (root / relativo).read_bytes()
        attesi = subprocess.check_output(["git", "-C", str(root), "show", f"{SHA}:officina-di-fisica/{relativo}"])
        if dati != attesi:
            raise ValueError(f"{relativo} differisce dal commit scientifico {SHA}")
        impronte[relativo] = impronta(dati)
        return dati
    items = {}
    for nome in ("C1", "C2", "C3", "C4", "C5", "C6", "lotto-001"):
        for r in json.loads(asset(f"content/{nome}.json")):
            assert r["id"] not in items
            items[r["id"]] = r
    for id_, versione in EDIZIONI.items():
        assert items[id_]["version"] == versione, id_
    asset("server/domain/assessment.py")
    spec = importlib.util.spec_from_file_location("correttore_fisica", root / "server/domain/assessment.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    c6 = Counter(r.get("exam", 0) for r in items.values() if r["course"] == "C6" and r["kind"] == "question")
    assert c6 == {0: 13, 1: 31, 2: 31, 3: 31}
    assert sum(r["kind"] == "question" and not r.get("exam") for r in items.values()) == 513
    out = {"sha_riscontro_byte_per_byte": SHA, "edizioni": EDIZIONI,
           "archimede": archimede(), "poiseuille": poiseuille(items["C2-Q071"], modulo.matches),
           "gas": gas(), "altre_prove": altre_prove(items, modulo.matches),
           "geometrie_canone": geometrie(asset),
           "copertura": {"ordinari_sei_corsi": 513, "ordinari_propri_C6": c6[0],
                         "quesiti_sigillati_per_esame": [c6[i] for i in (1, 2, 3)]},
           "fonti_sha256": impronte}
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
