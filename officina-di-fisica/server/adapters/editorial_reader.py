"""Optional handoff from an editorial snapshot to the reader's own Core session."""
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

URI = 'ui://cric/lettore-v1.html'
MIME = 'text/html;profile=mcp-app'
EXTENSION = 'io.modelcontextprotocol/ui'


def collections_url(origin):
    parsed = urlsplit(origin)
    local = parsed.hostname in {'localhost', '127.0.0.1', '::1'}
    if (not parsed.hostname or parsed.scheme not in ({'https', 'http'} if local else {'https'})
            or parsed.username is not None or parsed.password is not None
            or parsed.path not in ('', '/') or parsed.query or parsed.fragment
            or any(c.isspace() or c in '\\<>"\'()#?' for c in origin)):
        raise ValueError('Indica la sola origine HTTPS del lettore, oppure un indirizzo HTTP di loopback.')
    host = f'[{parsed.hostname}]' if ':' in parsed.hostname else parsed.hostname
    port = parsed.port
    authority = host if port is None else f'{host}:{port}'
    return f'{parsed.scheme}://{authority}/#raccolte'


class EditorialReader:
    def __init__(self, origin, exported):
        self.url = collections_url(origin)
        self.source = 'Biblioteca esportata' if exported else 'Biblioteca inclusa'
        # Load the fixed UI before confine_stdio removes file and socket access.
        template = Path(__file__).with_name('editorial_reader.html').read_text(encoding='utf-8')
        self.html = template.replace('CRIC_COLLECTIONS_URL', escape(self.url, quote=True))

    def supported_by(self, capabilities):
        if not isinstance(capabilities, dict):
            return False
        extensions = capabilities.get('extensions')
        ui = extensions.get(EXTENSION) if isinstance(extensions, dict) else None
        return isinstance(ui, dict) and isinstance(ui.get('mimeTypes'), list) and MIME in ui['mimeTypes']

    def descriptor(self):
        return {'uri': URI, 'name': 'Lettore CRIC', 'mimeType': MIME}

    def resource(self):
        return {'uri': URI, 'mimeType': MIME, 'text': self.html,
                '_meta': {'ui': {'csp': {'connectDomains': [], 'resourceDomains': []}}}}
