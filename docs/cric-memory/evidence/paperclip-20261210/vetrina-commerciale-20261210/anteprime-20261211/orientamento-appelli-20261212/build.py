"""Apply the 2026/27 calendar and orientation copy to the verified public site."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parent.parent / "diario-testi-fedeli-20261211"
EDITS = (
    ("Guarda i materiali e prova gli esempi qui nella pagina.",
     'Per prepararti al secondo appello, <a href="#programma">scegli un argomento e prova un esercizio</a>.'),
    ("Scegli l’argomento che vuoi ripassare. Per ogni corso trovi un esercizio gratuito con la soluzione e un contatto per chiedere ad Andrea le prossime date.",
     'Il calendario nazionale del semestre aperto 2026/27 prevede il primo appello il <time datetime="2026-12-10">10 dicembre 2026</time> e il secondo l’<time datetime="2027-01-11">11 gennaio 2027</time>. <a href="https://www.unime.it/didattica/semestre_aperto_2026">Consulta il calendario degli esami</a>.</p><p>Per scegliere cosa ripassare, prova l’esercizio della scheda e confronta i tuoi passaggi con la soluzione. Dalla stessa scheda puoi chiedere ad Andrea le date delle lezioni.'),
    ("muoverti fra due giornate del diario", "sfogliare il diario di esempio"),
    ("Le due giornate hanno dati inventati.", "Il diario di esempio usa dati inventati."),
)


def transform(site, reverse=False):
    path = site / "index.html"
    html = path.read_bytes().decode()
    for before, after in EDITS:
        old, new = (after, before) if reverse else (before, after)
        if html.count(old) != 1 or new in html:
            raise ValueError(f"Unexpected home copy: {old}")
        html = html.replace(old, new)
    path.write_bytes(html.encode())


def prior(script, *args):
    subprocess.run([sys.executable, "-B", str(BASE / script), *args], check=True)


def verify(site, negatives=False):
    if site.is_symlink() or any(p.is_symlink() for p in site.rglob("*")):
        raise ValueError("Symlink in public site")
    with tempfile.TemporaryDirectory() as temp:
        restored = Path(temp) / "restored"
        shutil.copytree(site, restored, symlinks=True)
        transform(restored, reverse=True)
        prior("build.py", "--verify", restored)
        if negatives:
            prior("counterproof.py", restored)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--counterproof", action="store_true")
    args = parser.parse_args()
    if args.verify or args.counterproof:
        verify(args.site, args.counterproof)
    else:
        if args.site.exists() or args.site.is_symlink():
            parser.error("Output already exists")
        with tempfile.TemporaryDirectory(dir=args.site.parent) as temp:
            candidate = Path(temp) / "site"
            prior("build.py", candidate)
            transform(candidate)
            verify(candidate)
            candidate.rename(args.site)
