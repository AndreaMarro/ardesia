"""Read exact inert observer bytes and the dated current-epoch provenance."""
import base64
import json
from .pipeline import sha

RUNTIME = 'e052213cf2547f3b377eb1ea11332bdae7911de1f2c43fa660c242e59faca91c'
RECEIPT = 'editorial/reviews/current/e052213cf2547f3b377eb1ea11332bdae7911de1f2c43fa660c242e59faca91c/epoch-review.json'
RECEIPT_SHA256='4d8b32e0a409e822c5a7a8b7d66a1bdeb8fbbe732a8f730ed448dcf2cadaf530'


def observed_bytes(path):
    """Decode only a pinned protocol data file; never import or execute it."""
    if path.suffix != '.b64':
        raise ValueError('Observed protocol must remain an inert base64 file')
    raw = path.read_bytes()
    if not raw.endswith(b'\n') or b'\n' in raw[:-1]:
        raise ValueError('Noncanonical inert protocol representation')
    value = base64.b64decode(raw[:-1], validate=True)
    if base64.b64encode(value) + b'\n' != raw:
        raise ValueError('Noncanonical inert protocol bytes')
    return value


def epoch_evidence(app):
    raw = (app / RECEIPT).read_bytes()
    if sha(raw) != RECEIPT_SHA256:
        raise ValueError('Current epoch provenance changed')
    receipt = json.loads(raw)
    visual = (app / receipt['visualReviewReceipt']).read_bytes()
    if sha(visual) != receipt['visualReviewReceiptSha256']:
        raise ValueError('Scoped visual review changed')
    return receipt
