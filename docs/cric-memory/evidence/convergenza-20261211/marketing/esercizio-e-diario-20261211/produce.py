#!/usr/bin/env python3
"""Assemble the prescribed social card and silent clip from genuine product material."""
import argparse
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from reportlab.graphics.barcode.qr import QrCodeWidget

ROOT = Path(__file__).resolve().parent
SOURCES = ROOT / "sources"
DIARY_START = ROOT.parents[2] / "paperclip-20261210/vetrina-commerciale-20261210/anteprime-20261211/apertura-editoriale-20261211/evidence/diario-pubblicato.jpg"
INK = "#162c47"
BLUE = "#123e91"
PAPER = "#f8f6ee"
YELLOW = "#f6d54b"
LINK = "https://cric.studio/prove/c2/"
FPS = 20


def font(site, size, serif=False, bold=False):
    face = "baskervville1.woff2" if serif else "worksans2.woff2"
    result = ImageFont.truetype(site / "assets" / face, size)
    if bold:
        try:
            axes = result.get_variation_axes()
            result.set_variation_by_axes([700 if axis["name"] == b"Weight" else axis["default"] for axis in axes])
        except OSError:
            pass
    return result


def qr_tile():
    code = QrCodeWidget(LINK, barLevel="M").qr
    code.make()
    side = code.getModuleCount()
    scale = 5
    image = Image.new("RGB", ((side + 8) * scale,) * 2, "white")
    draw = ImageDraw.Draw(image)
    for y, row in enumerate(code.modules):
        for x, bit in enumerate(row):
            if bit:
                px, py = (x + 4) * scale, (y + 4) * scale
                draw.rectangle((px, py, px + scale - 1, py + scale - 1), fill=INK)
    return image


def social(site):
    canvas = Image.new("RGB", (1080, 1350), PAPER)
    draw = ImageDraw.Draw(canvas)
    left = 72
    draw.text((left, 53), "CRIC  ·  Andrea Marro", font=font(site, 29, bold=True), fill=BLUE)
    draw.text((1008, 61), "FISICA PER MEDICINA", font=font(site, 21, bold=True), fill=INK, anchor="ra")
    draw.line((left, 114, 1008, 114), fill="#a2aaa8", width=2)
    draw.text((left, 155), "SEMESTRE FILTRO   /   MICROCORSO FLUIDI", font=font(site, 24, bold=True), fill=BLUE)
    draw.text((left, 204), "20 cm più in basso.", font=font(site, 91, serif=True), fill=INK)
    draw.text((left, 308), "Di quanto cambia la pressione?", font=font(site, 50, serif=True), fill=BLUE)
    draw.text((left, 398), "Due sonde sono immerse nello stesso recipiente d’acqua in quiete.", font=font(site, 26), fill=INK)
    graphic = Image.open(SOURCES / "schema-dalla-vetrina.png").convert("RGB")
    graphic = ImageOps.contain(graphic, (936, 485), Image.Resampling.LANCZOS)
    canvas.paste(graphic, ((1080 - graphic.width) // 2, 464))
    draw.text((left, 968), "C2 · Fluidi con Andrea Marro", font=font(site, 42, serif=True), fill=INK)
    draw.text((left, 1031), "39 €  ·  4 incontri da 90 minuti online in diretta", font=font(site, 30, bold=True), fill=INK)
    draw.text((left, 1076), "Materiali inclusi.", font=font(site, 27), fill=INK)
    draw.rectangle((0, 1141, 1080, 1350), fill=INK)
    draw.rectangle((left, 1173, left + 38, 1178), fill=YELLOW)
    draw.text((left, 1200), "Prova gratis l’esercizio", font=font(site, 45, bold=True), fill=PAPER)
    draw.text((left, 1270), "cric.studio/prove/c2/", font=font(site, 29), fill=PAPER)
    qr = qr_tile()
    canvas.paste(qr, (1008 - qr.width, 1141 + (209 - qr.height) // 2))
    canvas.save(ROOT / "fluidi-sociale-4x5.png", optimize=True)


def frame(site, picture, eyebrow, heading, explanation, foot):
    image = Image.new("RGB", (1280, 720), PAPER)
    draw = ImageDraw.Draw(image)
    draw.text((42, 26), "CRIC  ·  Andrea Marro", font=font(site, 23, bold=True), fill=INK)
    draw.text((1236, 31), eyebrow, font=font(site, 18, bold=True), fill=BLUE, anchor="ra")
    draw.line((42, 72, 1238, 72), fill="#abb1ab", width=2)
    draw.rectangle((42, 118, 89, 123), fill=YELLOW)
    draw.multiline_text((42, 149), heading, font=font(site, 55, serif=True), fill=INK, spacing=4)
    draw.multiline_text((42, 354), explanation, font=font(site, 26), fill=INK, spacing=11)
    right = (421, 101, 1237, 623)
    draw.rectangle(right, fill="#e8e7dc")
    shot = ImageOps.contain(picture, (right[2] - right[0] - 12, right[3] - right[1] - 12), Image.Resampling.LANCZOS)
    image.paste(shot, ((right[0] + right[2] - shot.width) // 2, (right[1] + right[3] - shot.height) // 2))
    draw.rectangle((0, 649, 1280, 720), fill=INK)
    draw.text((42, 669), foot, font=font(site, 24), fill=PAPER)
    draw.text((1238, 668), "cric.studio", font=font(site, 25, bold=True), fill=YELLOW, anchor="ra")
    return image


def movie(site):
    output = ROOT / "cric-prova-e-diario.mp4"
    raw = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", "0.32", "-i", str(SOURCES / "prova-c2.webm"),
                            "-t", "8", "-vf", f"fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    encode = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pixel_format", "rgb24",
                               "-video_size", "1280x720", "-framerate", str(FPS), "-i", "-", "-an", "-c:v",
                               "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p",
                               "-movflags", "+faststart", str(output)], stdin=subprocess.PIPE)
    exercise = "C2 · FLUIDI"
    offer = "Microcorso Fluidi · 39 € · 4 incontri da 90 minuti · materiali inclusi"
    for idx in range(8 * FPS):
        pixels = raw.stdout.read(1000 * 650 * 3)
        if len(pixels) != 1000 * 650 * 3:
            raise RuntimeError("The original screen recording ended early")
        shot = Image.frombytes("RGB", (1000, 650), pixels)
        sec = idx / FPS
        if sec < 1.65:
            heading, desc = "Prova un\nesercizio.", "Dalla pagina dei corsi\napri la prova gratuita."
        elif sec < 4.18:
            heading, desc = "Due sonde.\n20 cm.", "Quale sonda misura\nla pressione maggiore?\nDi quanto?"
            shot = shot.crop((40, 0, 970, 500))
        else:
            heading, desc = "2 kPa\nin più.", "La sonda più in basso\nmisura la pressione\nmaggiore."
            shot = shot.crop((44, 0, 605, 538))
        image = frame(site, shot, exercise, heading, desc, offer)
        encode.stdin.write(image.tobytes())
    raw.stdout.close()
    if raw.wait():
        raise RuntimeError("Screen recording decode failed")
    for filename, title, desc in [
        (DIARY_START, "2 dicembre", "Nel diario compare\nun altro problema.\nLe portate hanno\nunità diverse."),
        (SOURCES / "diario-4-dicembre.jpg", "4 dicembre", "Lo stesso problema\nè stato ripreso con\nun aiuto registrato."),
    ]:
        shot = Image.open(filename).convert("RGB").crop((88, 315, 1245, 800))
        image = frame(site, shot, "DIARIO DI STUDIO · ESEMPIO CON DATI INVENTATI", title, desc,
                      "Scegli una data e ritrova gli appunti di quel giorno.")
        for _ in range(3 * FPS):
            encode.stdin.write(image.tobytes())
    encode.stdin.close()
    if encode.wait():
        raise RuntimeError("MP4 encoding failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="Verified public candidate build with its licensed fonts")
    args = parser.parse_args()
    social(args.site.resolve())
    movie(args.site.resolve())
