"""Use the two visible captions as accessible names for the links to the book."""
from argparse import ArgumentParser
from pathlib import Path

EDITS = (
    ('aria-label="Sfoglia le pagine 72–74 del manuale"', 'aria-labelledby="didascalia-manuale"'),
    ('<span class="specimen-caption">', '<span class="specimen-caption" id="didascalia-manuale">'),
    ('aria-label="Sfoglia le tre pagine di esempio del manuale"', 'aria-labelledby="didascalia-estratto"'),
    ('<span>Una pagina vera del manuale.', '<span id="didascalia-estratto">Una pagina vera del manuale.'),
)


def apply(home):
    original = home.read_bytes().decode("utf-8")
    if all(original.count(after) == 1 and before not in original for before, after in EDITS):
        return
    text = original
    for before, after in EDITS:
        if text.count(before) != 1 or after in text:
            raise ValueError(f"Verificare il collegamento al manuale: {before}")
        text = text.replace(before, after)
    home.write_bytes(text.encode("utf-8"))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("home", type=Path)
    apply(parser.parse_args().home)
