"""Read exact inert observer bytes and the dated current-epoch provenance."""
import base64
import json
from .pipeline import sha

RUNTIME = '37f764f190399e4e1ce814528a948b1d164cad3d9f378d5850363a5c736e2aad'
RECEIPT = 'editorial/reviews/current/37f764f190399e4e1ce814528a948b1d164cad3d9f378d5850363a5c736e2aad/epoch-review.json'
RECEIPT_SHA256 = 'c5df372504c08e8b670f8890c7f92097ea6f9e40129cb349ba27421262ceb13e'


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
