"""Optional handoff from an editorial snapshot to the reader's own Core session."""
import json
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

from server.adapters.editorial_mcp import MCP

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


class ReaderMCP(MCP):
    """Add the optional reader view to the editorial CLI's stdio session."""

    def __init__(self, workspace, reader):
        super().__init__(workspace)
        self.reader = reader
        self.ui = False

    def handle(self, message):
        # The canonical adapter processes initialization, permissions, requests
        # and notifications. Extend only its successful reads or an unknown
        # resource method in a negotiated, initialized session.
        response = super().handle(message)
        if response is None or not isinstance(message, dict):
            return response
        method = message.get('method')
        params = message.get('params', {})
        if 'error' in response:
            if self.ui and self.phase == 'ready' and response['error']['code'] == -32601:
                if method == 'resources/list':
                    return self._reply(message, {'resources': [self.reader.descriptor()]})
                if method == 'resources/read':
                    if isinstance(params, dict) and params.get('uri') == URI:
                        return self._reply(message, {'contents': [self.reader.resource()]})
                    return {'jsonrpc': '2.0', 'id': message['id'],
                            'error': {'code': -32002, 'message': 'Risorsa non disponibile'}}
            return response
        result = response['result']
        if method == 'initialize':
            self.ui = 'read' in self.workspace.permissions and self.reader.supported_by(params.get('capabilities'))
            if self.ui:
                result['capabilities']['resources'] = {}
        elif method == 'tools/list' and self.ui:
            read_tool = next(tool for tool in result['tools'] if tool['name'] == 'read')
            read_tool['_meta'] = {'ui': {'resourceUri': URI}}
        elif method == 'tools/call' and params.get('name') == 'read' and not result.get('isError'):
            lesson = json.loads(result['content'][0]['text'])
            lesson['reader'] = {'source': self.reader.source, 'collectionsUrl': self.reader.url}
            result['structuredContent'] = lesson
            result['content'] = [{'type': 'text', 'text': json.dumps(lesson, ensure_ascii=False)},
                                 {'type': 'text', 'text': f'[Apri le raccolte ricevute in CRIC]({self.reader.url})'}]
        return response

    @staticmethod
    def _reply(message, result):
        return {'jsonrpc': '2.0', 'id': message['id'], 'result': result}
