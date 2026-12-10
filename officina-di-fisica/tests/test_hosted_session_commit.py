"""No SQL or external services. Simulate the native driver's commit failing after login."""
import io
import json
import unittest
from email.message import Message
from unittest.mock import Mock, patch

from server.adapters.hosted import Primary
from server.web import Handler


class SessionCommitTest(unittest.TestCase):
    def dispatch(self, failure):
        request = object.__new__(Handler)
        request.path = "/api/login"
        request.command = "POST"
        request.headers = Message()
        request.headers["X-Astra-Request"] = "1"
        request.headers["Content-Type"] = "application/json"
        request.headers["Content-Length"] = "2"
        request.rfile = io.BytesIO(b"{}")
        request.wfile = io.BytesIO()
        headers = {}
        request.send_response = Mock()
        request.send_header = headers.__setitem__
        request.end_headers = Mock()

        def authorize(*args):
            with Primary() as writer:
                request.cookie("synthetic", 60)
                return {"ok": True}

        request.authorized_request = authorize
        connection = Mock(in_transaction=True)
        connection.commit.side_effect = failure
        with patch.object(Primary, "open_primary", lambda db: setattr(db, "connection", connection)):
            request.dispatch_officina(True)
        connection.close.assert_called_once()
        return request.send_response.call_args.args[0], headers, json.loads(request.wfile.getvalue())

    def test_commit_error_does_not_replace_session_or_expose_driver_detail(self):
        status, headers, body = self.dispatch(ValueError("internal driver detail"))
        self.assertEqual(status, 503)
        self.assertNotIn("Set-Cookie", headers)
        self.assertNotIn("internal driver detail", body["error"])

    def test_success_sets_cookie(self):
        status, headers, body = self.dispatch(None)
        self.assertEqual(status, 200)
        self.assertIn("astra_session=synthetic", headers["Set-Cookie"])
        self.assertEqual(body, {"ok": True})
