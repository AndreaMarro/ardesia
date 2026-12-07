#!/usr/bin/env python3
"""C1 synthetic pilot; stdlib only. No app, network, model or student data."""
import argparse
import copy
import hashlib
import json
from fractions import Fraction
from pathlib import Path

FAMILY = "CRIC-C1-QVAR-PILOT"
VERSION = 1
PAGE = "https://chatgpt.com/space/page_1dc67378b45881919ab50b5b3e568270"
# Distance outward, distance return, duration outward, duration return, start coordinate.
SEEDS = [(12, 4, 4, 4, 0), (18, 6, 6, 2, 10),
         (12, 12, 4, 6, -5), (8, 16, 4, 4, 20),
         (24, 8, 6, 2, -10), (15, 5, 5, 5, 5)]
FIELDS = ("spostamento_m", "distanza_m", "velocita_media_m_s", "rapidita_media_m_s")
LABELS = ["corretto_con_motivo", "corretto_senza_motivo", "motivo_non_osservabile",
          "distanza_al_posto_dello_spostamento", "media_non_pesata_delle_velocita",
          "posizione_finale_al_posto_dello_spostamento", "errore_aritmetico_osservato",
          "unita_incoerente_osservata"]

def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n"

def exact(x):
    return str(Fraction(x))

def fvalue(x):
    if isinstance(x, bool) or not isinstance(x, (str, int, float)):
        raise ValueError("Valore numerico esatto richiesto")
    return Fraction(str(x))

def make_variants():
    blind, keys = [], []
    for index, (a, b, t1, t2, x0) in enumerate(SEEDS, 1):
        for direction in (1, -1):
            ident = f"{FAMILY}:{VERSION}:{index:02}:{'p' if direction == 1 else 'm'}"
            x1, x2 = x0 + direction*a, x0 + direction*(a-b)
            total = t1+t2
            row = {
                "id": ident, "family": FAMILY, "version": VERSION,
                "reference": {"scheda": "SC-C1-01", "compagno": "EXT-02", "page": PAGE},
                "stato": "DRAFT_SINTETICO_NON_INTEGRATO",
                "model": "Moto su una retta, primo tratto e ritorno senza altre inversioni. Velocità costante in ciascun tratto; inversione idealizzata istantanea. Il tempo totale include entrambi i tratti.",
                "parametri": {"x0_m": x0, "x1_m": x1, "x2_m": x2,
                              "t_primo_s": t1, "t_ritorno_s": t2},
                "traccia": f"Su un asse orientato una persona parte da x={x0} m, raggiunge x={x1} m in {t1} s e torna fino a x={x2} m nei successivi {t2} s.",
                "qualitativa": "Prima del calcolo, prevedi il segno della velocità media e se la rapidità media sarà uguale al suo modulo o maggiore. Motiva con il percorso.",
                "numerica": "Calcola spostamento, distanza percorsa, velocità media e rapidità media sull'intero intervallo. Scrivi separatamente calcoli, unità e motivazione.",
                "trasferimento": "Se aggiungiamo +20 m a tutte e tre le coordinate senza cambiare moto e tempi, quali dei quattro risultati cambiano? Spiega perché.",
                "nota": "Il solo numero non permette di attribuire uno specifico ragionamento."
            }
            answers = [direction*(a-b), a+b, Fraction(direction*(a-b), total), Fraction(a+b, total)]
            key = {
                "id": ident, "version": VERSION,
                "valori": dict(zip(FIELDS, map(exact, answers))),
                "unita": {"spostamento_m": "m", "distanza_m": "m", "velocita_media_m_s": "m/s", "rapidita_media_m_s": "m/s"},
                "segno_velocita": "positivo" if answers[2] > 0 else "negativo" if answers[2] < 0 else "zero",
                "confronto": "rapidita_maggiore_del_modulo_velocita",
                "trasferimento": "Nessuno dei quattro cambia: nelle differenze di coordinate la stessa traslazione si cancella.",
                "review": "Da sottoporre a revisore indipendente senza questa chiave e a revisione didattica umana.",
            }
            blind.append(row)
            keys.append(key)
    return blind, keys

def oracle_by_seconds(row):
    """Alternative computation: integrate the two velocities second by second."""
    p = row["parametri"]
    u = Fraction(p["x1_m"]-p["x0_m"], p["t_primo_s"])
    v = Fraction(p["x2_m"]-p["x1_m"], p["t_ritorno_s"])
    increments = [u]*p["t_primo_s"] + [v]*p["t_ritorno_s"]
    position = Fraction(p["x0_m"])
    distance = Fraction(0)
    for dx in increments:
        position += dx
        distance += abs(dx)
    if position != p["x2_m"]:
        raise ValueError("Traiettoria non chiusa sul punto finale")
    displacement = sum(increments, Fraction(0))
    return dict(zip(FIELDS, (displacement, distance, displacement/len(increments), distance/len(increments))))

def validate_key(row, key):
    if key["id"] != row["id"] or key["version"] != row["version"]:
        raise ValueError("ID/versione non corrispondenti")
    expected = oracle_by_seconds(row)
    if set(key["valori"]) != set(FIELDS):
        raise ValueError("Campi numerici mancanti o aggiunti")
    for field in FIELDS:
        if fvalue(key["valori"][field]) != expected[field]:
            raise ValueError("Risposta errata: "+field)
    required_units = {"spostamento_m": "m", "distanza_m": "m", "velocita_media_m_s": "m/s", "rapidita_media_m_s": "m/s"}
    if key["unita"] != required_units:
        raise ValueError("Unità errate")
    if not expected["rapidita_media_m_s"] > abs(expected["velocita_media_m_s"]):
        raise ValueError("La famiglia deve contenere due tratti non nulli in versi opposti")
    sign = "positivo" if expected["velocita_media_m_s"]>0 else "negativo" if expected["velocita_media_m_s"]<0 else "zero"
    if key["segno_velocita"] != sign:
        raise ValueError("Segno errato")

def diagnosis_cases():
    texts = [
        "Spostamento 22−10=12 m; tempo 6+2=8 s; velocità media 12/8=1,5 m/s.",
        "La velocità media è 1,5 m/s.",
        "La strada totale è 18+6=24 m; la uso per la velocità media: 24/8=3 m/s.",
        "La velocità media è 3 m/s.",
        "Le velocità nei due tratti sono +3 e −3 m/s; faccio la loro media aritmetica: (3−3)/2=0 m/s.",
        "Divido la posizione finale per il tempo totale: 22/8=2,75 m/s.",
        "La velocità media è (22−10)/(6+2)=12/8=2 m/s.",
        "La velocità media è 12 m / 8 s = 1,5 km/h."
    ]
    expected_labels = [LABELS[0], LABELS[1], LABELS[3], LABELS[2], LABELS[4], LABELS[5], LABELS[6], LABELS[7]]
    params = {"x0_m": 10, "x1_m": 28, "x2_m": 22, "t_primo_s": 6, "t_ritorno_s": 2}
    blind = [{"id": f"C1-DIAG-{i:02}", "version": 1, "parametri": params,
              "risposta_sintetica": text} for i, text in enumerate(texts, 1)]
    keys = [{"id": row["id"], "diagnosi": lab, "correzione_m_s": "3/2"} for row, lab in zip(blind, expected_labels)]
    return blind, keys

def check_submission(submission, truth):
    if not isinstance(submission, list) or len(submission) != len(truth):
        raise ValueError("Serve un array con tutti gli ID")
    by_id = {}
    for item in submission:
        if not isinstance(item, dict) or set(item) != {"id", "diagnosi", "correzione_m_s"}:
            raise ValueError("Schema risposta non valido")
        if item["id"] in by_id:
            raise ValueError("ID duplicato")
        by_id[item["id"]] = item
    if set(by_id) != {x["id"] for x in truth}:
        raise ValueError("ID mancanti o estranei")
    for expected in truth:
        actual = by_id[expected["id"]]
        if actual["diagnosi"] != expected["diagnosi"]:
            raise ValueError("Diagnosi non sostenuta dal testo: "+expected["id"])
        if fvalue(actual["correzione_m_s"]) != fvalue(expected["correzione_m_s"]):
            raise ValueError("Correzione numerica errata: "+expected["id"])

def rejected(call):
    try:
        call()
    except (ValueError, KeyError, TypeError, ZeroDivisionError):
        return True
    raise AssertionError("Controprova errata accettata")

def build(root):
    blind, keys = make_variants()
    db, dk = diagnosis_cases()
    assert len(blind) == 12 and len({r["id"] for r in blind}) == 12
    negative_count = 0
    for row, key in zip(blind, keys):
        validate_key(row, key)
        # Coordinate translation leaves all four physical results unchanged.
        translated = copy.deepcopy(row)
        for field in ("x0_m", "x1_m", "x2_m"):
            translated["parametri"][field] += 20
        assert oracle_by_seconds(translated) == oracle_by_seconds(row)
        assert json.loads(canonical(row)) == row
        for field in FIELDS:
            bad = copy.deepcopy(key)
            bad["valori"][field] = exact(fvalue(bad["valori"][field])+1)
            assert rejected(lambda: validate_key(row, bad))
            negative_count += 1
        bad = copy.deepcopy(key)
        bad["unita"]["velocita_media_m_s"] = "km/h"
        assert rejected(lambda: validate_key(row, bad))
        negative_count += 1
    # Correct fixtures, reversed order, and decimal numeric representation.
    check_submission(dk, dk)
    check_submission(list(reversed(dk)), dk)
    decimals = [{**r, "correzione_m_s": 1.5} for r in dk]
    check_submission(decimals, dk)
    # Wrong number alone must not be assigned the explicit distance confusion.
    trials = []
    bad = copy.deepcopy(dk); bad[3]["diagnosi"] = LABELS[3]; trials.append(bad)
    bad = copy.deepcopy(dk); bad[1]["diagnosi"] = LABELS[0]; trials.append(bad)
    bad = copy.deepcopy(dk); bad[0]["correzione_m_s"] = "3"; trials.append(bad)
    bad = copy.deepcopy(dk); bad[1]["id"] = bad[0]["id"]; trials.append(bad)
    trials.append(dk[:-1])
    bad = copy.deepcopy(dk); bad[0]["unit"] = "m/s"; trials.append(bad)
    for bad in trials:
        assert rejected(lambda: check_submission(bad, dk))
    # Persistence is only a local JSON fixture; no product state is implied.
    saved = {
        "schema": "cric-c1-pilot-notebook/1", "variant": blind[2],
        "attempts": [{"value": "3", "unit": "m/s", "reason": None,
                      "number_status": "incorrect", "reason_status": "not_observed"}],
        "draft_reason": "Sto distinguendo posizione finale e spostamento.",
        "provenance": "synthetic_local_fixture", "product_integrated": False
    }
    payloads = {
        "input/varianti_cieche.json": {"schema": "cric-c1-variants/1", "items": blind},
        "input/diagnosi_cieca.json": {"schema": "cric-c1-diagnosis/1", "allowed_labels": LABELS, "items": db},
        "revisione/chiave_varianti.json": {"schema": "cric-c1-answer-key/1", "items": keys},
        "revisione/chiave_diagnosi.json": dk,
        "revisione/quaderno_sintetico.json": saved
    }
    for rel, obj in payloads.items():
        dest = root/rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(canonical(obj), encoding="utf-8")
    reopened = json.loads((root/"revisione/quaderno_sintetico.json").read_text(encoding="utf-8"))
    assert reopened == saved
    assert reopened["variant"]["id"] == keys[2]["id"]
    assert reopened["attempts"][0]["reason_status"] == "not_observed"
    report = {
        "schema": "cric-c1-verification/1",
        "scope": "Esecuzione locale Python stdlib su soli dati sintetici. Nessun provider e nessuno studente.",
        "variants": 12, "oracle": "Integrazione discreta secondo per secondo, Fraction esatto.",
        "positive_keys": 12, "translated_origins_checked": 12,
        "incorrect_keys_rejected": negative_count,
        "diagnosis_positive_submissions": 3, "diagnosis_negative_submissions_rejected": len(trials),
        "diagnosis_cases": len(db),
        "persistence": "JSON scritto su disco e riletto; uguaglianza verificata, ID e distinzione motivo non osservato conservati.",
        "limits": ["La controprova usa lo stesso processo e autore: non è una review esterna.",
                   "Le etichette diagnostiche sono una chiave editoriale sintetica, non un classificatore validato.",
                   "Non integrato nel lettore CRIC, non approvato editorialmente, non pubblicato."],
        "sha256": {rel: hashlib.sha256((root/rel).read_bytes()).hexdigest() for rel in payloads},
        "result": "PASS"
    }
    (root/"revisione/verifica.json").write_text(canonical(report), encoding="utf-8")
    print(canonical(report))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--submission", type=Path, help="Valuta JSON di diagnosi di un revisore; non invia nulla.")
    args = parser.parse_args()
    if args.submission:
        submitted = json.loads(args.submission.read_text(encoding="utf-8"))
        check_submission(submitted, diagnosis_cases()[1])
        print("PASS: schema, ID, diagnosi e correzioni esatte.")
    else:
        build(args.out)
if __name__ == "__main__":
    main()
