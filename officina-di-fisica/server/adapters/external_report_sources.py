"""Parse an optional provider reference without fetching any external data."""
from urllib.parse import urlsplit, urlunsplit

from ..domain.external_reports import InvalidSignal, PROVIDERS, _text


def normalize_source_url(value, provider):
    if value in (None, ""):
        return None
    raw = _text(value, "sourceUrl", 2048)
    try:
        url = urlsplit(raw)
        port = url.port
    except ValueError as exc:
        raise InvalidSignal("Indirizzo della fonte non valido.") from exc
    host = (url.hostname or "").lower()
    if url.scheme != "https" or url.username or url.password or port not in (None, 443):
        raise InvalidSignal("Usa un collegamento HTTPS senza credenziali.")
    domains = PROVIDERS[provider]
    if not domains or not any(host == d or host.endswith("." + d) for d in domains):
        raise InvalidSignal("Il dominio non corrisponde alla fonte scelta.")
    # Query strings and fragments can carry invitation/session tokens. Never retain them.
    return urlunsplit(("https", host, url.path or "/", "", ""))
