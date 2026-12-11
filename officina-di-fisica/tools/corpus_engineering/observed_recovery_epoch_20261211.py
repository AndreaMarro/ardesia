"""Read exact inert observer bytes and the dated current-epoch provenance."""
import base64
import json
from .pipeline import sha

RUNTIME = 'fd7a3e6aee0ccf14e8e2ce4c67a913473be9bd1a9fdf86b83b696fb408c86639'
RECEIPT = 'editorial/reviews/current/fd7a3e6aee0ccf14e8e2ce4c67a913473be9bd1a9fdf86b83b696fb408c86639/epoch-review.json'
RECEIPT_SHA256 = '26b8e125e5b44919572be28cc9a7e50c113425b4b6ae69242466adb74483e81b'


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
