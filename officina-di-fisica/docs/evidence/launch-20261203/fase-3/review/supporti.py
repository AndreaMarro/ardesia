#!/usr/bin/env python3
"""Misure indipendenti in PDF e PNG, confronto con il replay del lettore.

Richiede PyMuPDF, Pillow e pdftotext. Uso: python3 supporti.py PROVE_AUTORE REPLAY.
"""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

import fitz
from PIL import Image

TABELLE = {"C2-E007": [["ρp", "Vi", "Ve"], ["800", "360", "90"], ["900", "405", "45"]],
           "C3-E003": [["p", "T", "V"], ["100", "300", "0,49884"], ["200", "300", "0,24942"], ["100", "360", "0,598608"]]}


def dati_pdf(file, alts):
    with fitz.open(file) as doc:
        pages = [p.rect for p in doc]
        assert all(abs(p.width - 595) < 1 and abs(p.height - 842) < 1 for p in pages)
        paths = []
        for i, p in enumerate(doc):
            for shape in p.get_drawings():
                if shape["fill"]:
                    color = tuple(round(v * 255) for v in shape["fill"])
                    paths.append((color, shape["rect"], i + 1))
        def forme(colore):
            return [(rect, page) for rgb, rect, page in paths if rgb == colore]
        alt_figure = []
        for i in range(1, doc.xref_length()):
            if "/S /Figure" in doc.xref_object(i):
                tipo, alt = doc.xref_get_key(i, "Alt")
                if tipo == "string":
                    alt_figure.append(alt)
        dati = {"pagine": len(pages), "formato_pt": [round(pages[0].width, 2), round(pages[0].height, 2)],
                "figure_con_alt": len(alt_figure), "sha256": hashlib.sha256(file.read_bytes()).hexdigest()}
        key = file.name[:7]
        proposta = "bozza" in file.name
        if proposta:
            assert alt_figure == alts[key], file
        if key == "C2-E007":
            acqua, = forme((226, 241, 245) if proposta else (200, 227, 219))
            prismi = forme((255, 242, 189) if proposta else (229, 204, 174))
            attesi = [.8, .9] if proposta else [60 / 94]
            frazioni = [(r.y1 - acqua[0].y0) / r.height for r, p in prismi if p == acqua[1]]
            assert len(frazioni) == len(attesi) and all(abs(x-y) < 1e-4 for x,y in zip(frazioni, attesi))
            dati.update(rapporto_immerso_fisico=frazioni, pagina_figura=acqua[1], y_acqua_pt=acqua[0].y0)
        elif key == "C3-E003" and proposta:
            barre = sorted(forme((108, 156, 173)) + forme((186, 210, 219)), key=lambda a:a[0].y0)
            assert len({p for r,p in barre}) == 1 and len({round(r.x0, 3) for r,p in barre}) == 1
            rapporti = [r.width / barre[0][0].width for r,p in barre]
            assert len(rapporti) == 3 and all(abs(x-y) < 1e-4 for x,y in zip(rapporti, [1,.5,1.2]))
            dati.update(rapporti_lunghezze_stampa=rapporti, pagina_figura=barre[0][1])
        elif key == "C2-Q071" and proposta:
            cerchi = forme((213, 231, 223))
            assert len(cerchi) == 2 and max(abs(r.width-r.height) for r,p in cerchi) < .02
            rapporto = cerchi[0][0].width / cerchi[1][0].width
            assert abs(rapporto - 1.5) < 1e-4
            assert "81/16" not in doc[0].get_text()
            dati.update(rapporto_diametri_stampa=rapporto, pagina_sezioni=cerchi[0][1])
    if key in TABELLE and proposta:
        estratto = subprocess.check_output(["pdftotext", "-layout", str(file), "-"], text=True).replace("\u200b", "")
        righe = [" ".join(r.split()) for r in estratto.splitlines()]
        assert all(" ".join(row) in righe for row in TABELLE[key][1:])
        dati["righe_numeriche_in_testo_PDF"] = TABELLE[key][1:]
    return dati


def dati_schermo(file):
    im = Image.open(file).convert("RGB")
    assert im.size == (320, 780)
    colors = {"aria": (255,242,189), "immerso": (82,151,175)}
    xs = sorted({x for x in range(im.width) for y in range(im.height) if im.getpixel((x,y)) == colors["immerso"]})
    gruppi = [[xs[0]]]
    for x in xs[1:]:
        if x != gruppi[-1][-1] + 1:
            gruppi.append([])
        gruppi[-1].append(x)
    assert len(gruppi) == 2
    data = []
    for i, gruppo in enumerate(gruppi):
        x = gruppo[len(gruppo)//2]
        ys = {k:[y for y in range(im.height) if im.getpixel((x, y)) == c] for k,c in colors.items()}
        alto, pelo, fondo = min(ys["aria"]), min(ys["immerso"]), max(ys["immerso"]) + 1
        frazione = (fondo - pelo) / (fondo - alto)
        assert abs(frazione - [.8,.9][i]) < .02
        data.append({"x": x, "y_campione": [alto,pelo,fondo], "frazione_dal_raster": frazione})
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("autore", type=Path)
    parser.add_argument("replica", type=Path)
    args = parser.parse_args()
    a,b = [json.loads((p/"ricevuta-editoriale.json").read_bytes()) for p in [args.autore, args.replica]]
    for field in ("editor","lettore","lotti","motori","ruoli","carta","dopoImport","dopoTutteLeProve"):
        assert a[field] == b[field], field
    assert len(b["editor"]) == len(b["lettore"]) == len(b["carta"]) == 6
    assert b["dopoImport"] == b["dopoTutteLeProve"]
    assert not b["erroriBrowser"] and not b["richiesteEsterne"]
    originali = {s["id"]: s["misure"] for s in a["editor"] if s["browser"] == "Chromium"}
    alts = {key: [f["alt"] for f in misure["figure"]] for key,misure in originali.items()}
    for s in b["editor"]:
        metriche = s["misure"]
        assert metriche["viewport"] == metriche["larghezzaPagina"] == 320
        assert all(m["scroll"] <= m["client"] + 1 and not m["errori"] and m["mathml"] for m in metriche["formule"])
        if s["id"] in TABELLE:
            assert metriche["tabelleMathML"] == [TABELLE[s["id"]]]
    file = sorted(args.autore.glob("*.pdf"))
    assert len(file) == 6
    png = [name for name in a["sha256File"] if name.endswith(".png")]
    assert len(png) == 8 and all(a["sha256File"][n] == b["sha256File"][n] for n in png)
    pagine_uguali = 0
    for documento in file:
        with fitz.open(documento) as originale, fitz.open(args.replica / documento.name) as replica:
            assert len(originale) == len(replica)
            for p1, p2 in zip(originale, replica):
                assert p1.get_pixmap().samples == p2.get_pixmap().samples
                assert p1.get_text() == p2.get_text()
                pagine_uguali += 1
    risultato = {"prodotto": b["prodotto"], "replay_inizio_UTC": b["iniziatoUTC"],
                 "replay_fine_UTC": b["finitoUTC"], "motori": b["motori"], "anteprime_confrontate": len(b["editor"]),
                 "png_identici_al_byte": len(png), "pagine_PDF_identiche_testo_e_pixel_72dpi": pagine_uguali,
                 "letture_rieseguite": len(b["lettore"]), "tabelle_su_entrambi_i_motori": TABELLE,
                 "singola_pagina_320_senza_overflow": True,
                 "PDF_autore": {p.name: dati_pdf(p, alts) for p in file},
                 "raster_320_prismi": dati_schermo(args.replica / "C2-E007-bozza-v2-320.png")}
    print(json.dumps(risultato, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
