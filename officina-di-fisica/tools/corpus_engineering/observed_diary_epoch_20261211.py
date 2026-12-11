"""Read exact inert observer bytes and the dated current-epoch provenance."""
import base64
import json
from .pipeline import sha

RUNTIME = '2b0a5b1a2693d60846174d8c99eb2f65fa01a7be5aa3ac9bc49248ce4a491462'
RECEIPT = 'editorial/reviews/current/2b0a5b1a2693d60846174d8c99eb2f65fa01a7be5aa3ac9bc49248ce4a491462/epoch-review.json'
RECEIPT_SHA256 = 'b2d3e54b8e650726fc6129afe17d452d34eb14c5658dac0a357059bdf29c18b7'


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
