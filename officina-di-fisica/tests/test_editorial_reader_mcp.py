import json
import unittest
from server.adapters.editorial_mcp import MCP
from tools.editorial_reader import ReaderMCP, EditorialReader, EXTENSION, MIME, URI, collections_url
from server.editorial.service import EditorialWorkspace


class EditorialReaderTests(unittest.TestCase):
    def setUp(self):
        rows = [{'id': 'C2-L004', 'course': 'C2', 'kind': 'lesson', 'version': 1,
                 'title': 'Galleggiamento', 'blocks': [{'type': 'text', 'text': 'Confronta le densità.'}]}]
        self.workspace = EditorialWorkspace(rows, {'C2'}, {}, ['read'])
        self.reader = EditorialReader('http://127.0.0.1:8080', True)

    def session(self, reader=None, widget=False, workspace=None):
        workspace = workspace or self.workspace
        server = ReaderMCP(workspace, reader) if reader else MCP(workspace)
        capabilities = {'extensions': {EXTENSION: {'mimeTypes': [MIME]}}} if widget else {}
        def request(method, **params):
            return server.handle({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params})
        init = request('initialize', protocolVersion='2025-11-25', capabilities=capabilities)
        server.handle({'jsonrpc': '2.0', 'method': 'notifications/initialized'})
        return init['result']['capabilities'], request

    def test_widget_is_negotiated_and_text_reaches_same_reader(self):
        responses = []
        for widget in [False, True]:
            with self.subTest(widget=widget):
                capabilities, request = self.session(self.reader, widget)
                read = request('tools/list')['result']['tools'][0]
                self.assertEqual('resources' in capabilities, widget)
                self.assertEqual('_meta' in read, widget)
                if widget:
                    self.assertEqual(read['_meta']['ui']['resourceUri'], URI)
                    self.assertEqual(request('resources/list')['result']['resources'][0]['uri'], URI)
                    resource = request('resources/read', uri=URI)['result']['contents'][0]
                    self.assertEqual(resource['mimeType'], MIME)
                    self.assertIn(self.reader.url, resource['text'])
                    self.assertIn('error', request('resources/read', uri='ui://cric/autre'))
                else:
                    self.assertIn('error', request('resources/read', uri=URI))
                reply = request('tools/call', name='read', arguments={'id': 'C2-L004'})['result']
                self.assertEqual(reply['structuredContent'], json.loads(reply['content'][0]['text']))
                self.assertIn(self.reader.url, reply['content'][1]['text'])
                responses.append(reply['structuredContent'])
        self.assertEqual(responses[0], responses[1])

    def test_old_session_and_denied_reads_have_no_personal_data(self):
        _, plain = self.session(widget=True)
        baseline = plain('tools/call', name='read', arguments={'id': 'C2-L004'})['result']
        self.assertNotIn('reader', json.loads(baseline['content'][0]['text']))
        _, linked = self.session(self.reader, True)
        unavailable = linked('tools/call', name='read', arguments={'id': 'C5-L001'})['result']
        self.assertTrue(unavailable['isError'])
        self.assertNotIn('structuredContent', unavailable)
        empty = EditorialWorkspace([], {'C2'}, {}, ['search'])
        caps, search_only = self.session(self.reader, True, empty)
        self.assertNotIn('resources', caps)
        self.assertIn('error', search_only('resources/read', uri=URI))

    def test_links_use_only_an_installed_reader_origin(self):
        self.assertEqual(collections_url('https://cric.example/'), 'https://cric.example/#raccolte')
        for origin in ['http://cric.example', 'https://u@cric.example', 'https://cric.example/private',
                       'https://cric.example/?id=123', 'https://cric.example/#persona', 'file:///tmp/lezione']:
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                collections_url(origin)
