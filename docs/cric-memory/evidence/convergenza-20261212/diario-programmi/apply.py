"""Insert the public programme link after the diary demo in a built home page."""
import argparse
from pathlib import Path

NOTE = '<p class="diario-fonte">Qui la scelta vale soltanto per la dimostrazione.</p>'
LINK = '<a class="line" href="#programma">Confronta i microcorsi e i prezzi <span aria-hidden="true">→</span></a>'


def apply(home):
    original = home.read_bytes()
    text = original.decode("utf-8")
    if text.count('id="programma"') != 1 or text.count(NOTE) != 1:
        raise ValueError("Verificare il programma e il punto di inserimento nel diario")
    if NOTE + "\n        " + LINK in text:
        return
    if LINK in text:
        raise ValueError("Collegamento già presente altrove")
    candidate = text.replace(NOTE, NOTE + "\n        " + LINK, 1)
    home.write_bytes(candidate.encode("utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("home", type=Path)
    apply(parser.parse_args().home)
