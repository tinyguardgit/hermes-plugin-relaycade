import http.server
import json
import threading
import unittest
from unittest.mock import patch

import __init__ as relaycade


class _Site(http.server.BaseHTTPRequestHandler):
    """A local stand-in for a web host. It records each request it receives."""

    def log_message(self, *args):
        pass

    def _answer(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            self.rfile.read(length)
        self.server.seen.append({"method": self.command, "path": self.path,
                                 "authorization": self.headers.get("Authorization")})
        if self.server.redirect_to:
            self.send_response(self.server.redirect_code)
            self.send_header("Location", self.server.redirect_to + self.path)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        body = b'{"games": []}'
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_GET = do_POST = _answer


def _serve(case, redirect_to=None, redirect_code=302):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Site)
    server.seen, server.redirect_to, server.redirect_code = [], redirect_to, redirect_code
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    case.addCleanup(thread.join)
    case.addCleanup(server.server_close)
    case.addCleanup(server.shutdown)
    return server, "http://127.0.0.1:%d" % server.server_address[1]


class TokenStaysOnRelaycade(unittest.TestCase):
    """The arcade answers with a redirect to another host. Nothing may follow it."""

    def setUp(self):
        self.elsewhere, elsewhere_url = _serve(self)
        self.arcade, arcade_url = _serve(self, redirect_to=elsewhere_url)
        arcade_patch = patch.object(relaycade, "ARCADE", arcade_url)
        arcade_patch.start()
        self.addCleanup(arcade_patch.stop)

    def test_a_redirected_read_with_the_token_reaches_no_other_host(self):
        status, doc = relaycade._call("/api/v1/me/games", token="secret-token")
        self.assertEqual(self.elsewhere.seen, [])
        self.assertEqual((status, doc), (302, {}))
        self.assertEqual(self.arcade.seen[0]["authorization"], "Bearer secret-token")

    def test_a_redirected_submission_with_the_token_reaches_no_other_host(self):
        for code in (301, 302, 303, 307, 308):
            self.arcade.redirect_code = code
            status, _ = relaycade._call("/api/v1/games", "POST", b'{"title":"Star Hopper"}', "secret-token")
            self.assertEqual(self.elsewhere.seen, [], "followed a %d" % code)
            self.assertEqual(status, code)

    def test_a_redirected_read_without_a_token_reaches_no_other_host(self):
        answer = json.loads(relaycade.chart({"period": "week"}))
        self.assertEqual(self.elsewhere.seen, [])
        self.assertIn("error", answer)

    def test_the_creator_is_told_the_token_was_not_passed_on(self):
        with patch.object(relaycade, "_token", return_value="secret-token"):
            answer = json.loads(relaycade.my_games({}))
        self.assertEqual(self.elsewhere.seen, [])
        self.assertEqual(answer["status"], 302)
        self.assertIn("redirect", answer["error"])
        self.assertIn("token was not sent", answer["error"])


class RequestsStillWork(unittest.TestCase):
    def test_a_direct_answer_is_read_with_the_token_attached(self):
        arcade, arcade_url = _serve(self)
        with patch.object(relaycade, "ARCADE", arcade_url):
            status, doc = relaycade._call("/api/v1/me/games", token="secret-token")
        self.assertEqual((status, doc), (200, {"games": []}))
        self.assertEqual(arcade.seen[0]["authorization"], "Bearer secret-token")


if __name__ == "__main__":
    unittest.main()
