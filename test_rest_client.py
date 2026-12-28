"""Offline tests for the example CLI's explicit anchor policy."""
import unittest
from unittest.mock import patch

from recall_context import CoverageError
from rest_client import recall


class RecallTests(unittest.TestCase):
    def setUp(self):
        self.hit = {"entryHash": "a" * 64, "timestamp": "2026-01-02T09:00:00Z",
                    "sessionId": "demo-example", "type": "user", "content": "Proposal"}
        self.empty = {"messages": [], "count": 0, "totalMatches": 0}
        self.page = {"messages": [self.hit], "count": 1, "totalMatches": 1}

    @patch("rest_client.request")
    def test_empty_window(self, send):
        send.return_value = self.empty
        self.assertEqual(recall("export")["candidates"], [])
        self.assertEqual(send.call_args.args, ("/recall",))
        self.assertEqual(send.call_args.kwargs["q"], "export")
        self.assertLessEqual(send.call_args.kwargs["_timeout"], 30)

    @patch("rest_client.request")
    def test_single_archive_fallback(self, send):
        send.return_value = self.empty
        result = recall("export", historical=True)
        self.assertEqual(result["candidates"], [])
        self.assertEqual(send.call_count, 2)
        self.assertEqual(send.call_args.kwargs["full"], "true")
        self.assertNotIn("from", send.call_args.kwargs)

    @patch("rest_client.request")
    def test_anchor_is_not_implicit(self, send):
        send.return_value = self.page
        self.assertEqual(recall("export")["candidates"], [self.hit])
        self.assertEqual(send.call_count, 1)

    @patch("rest_client.request")
    def test_unknown_anchor_rejected(self, send):
        send.return_value = self.page
        with self.assertRaises(CoverageError):
            recall("export", anchor="b" * 64)
        self.assertEqual(send.call_count, 1)

    @patch("rest_client.request")
    def test_selected_anchor_checks_lookup(self, send):
        send.side_effect = [self.page, {"found": True, "message": self.hit}] + [self.page] * 4
        result = recall("export", anchor=self.hit["entryHash"], profile="native")
        self.assertEqual(result["records"], [self.hit])
        self.assertEqual(send.call_args_list[1].args[0], "/lookup")
        self.assertEqual(send.call_args_list[2].args[0], "/time/window")

    @patch("rest_client.request")
    def test_default_context_is_lexical_and_partial(self, send):
        send.side_effect = [self.page, {"found": True, "message": self.hit}] + [self.page] * 4
        result = recall("export", anchor=self.hit["entryHash"])
        self.assertEqual(result["coverage"], "partial")
        self.assertEqual(send.call_args_list[2].args[0], "/recall")
        self.assertEqual(send.call_args_list[2].kwargs["q"], "export")

    def test_blank_query(self):
        with self.assertRaises(ValueError):
            recall(" ")


class TransportTests(unittest.TestCase):
    def test_error_envelope_and_byte_cap(self):
        from rest_client import request, MAX_RESPONSE_BYTES
        from unittest.mock import Mock
        with patch("rest_client.Path.read_text", return_value="BUBU_CTL_TOKEN=fixture"), patch("rest_client.http.client.HTTPConnection") as conn:
            response = conn.return_value.getresponse.return_value
            response.status = 200
            for raw in (b'{"error":"unavailable","success":true}', b"x" * (MAX_RESPONSE_BYTES+1)):
                response.read.return_value = raw
                with self.assertRaises(CoverageError):
                    request("/recall", _timeout=2)
                response.read.assert_called_with(MAX_RESPONSE_BYTES+1)
                self.assertEqual(conn.call_args.kwargs["timeout"], 2)

if __name__ == "__main__":
    unittest.main()
