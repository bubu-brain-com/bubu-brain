"""Offline checks for the documented REST search policy."""
import unittest
from unittest.mock import patch

from rest_client import recall


class RecallTests(unittest.TestCase):
    def setUp(self):
        self.hit = {"entryHash": "a" * 64, "timestamp": "2026-12-12T12:00:00Z"}
        self.empty = {"messages": []}

    @patch("rest_client.request")
    def test_empty_window(self, send):
        send.return_value = self.empty
        self.assertEqual(recall("Orchid"), [])
        send.assert_called_once_with("/recall", q="Orchid", limit=5)

    @patch("rest_client.request")
    def test_missing_anchor(self, send):
        send.return_value = self.empty
        self.assertEqual(recall("Orchid", historical=True), [])
        self.assertEqual(send.call_count, 2)

    @patch("rest_client.request")
    def test_historical_anchor(self, send):
        send.side_effect = [self.empty] + [{"messages": [self.hit]}] * 5
        self.assertEqual(recall("Orchid", historical=True, session="test"), [self.hit])
        requests = [item.kwargs for item in send.call_args_list]
        self.assertEqual([i for i, r in enumerate(requests) if "full" in r], [1])
        self.assertEqual(requests[1]["full"], "true")
        self.assertNotIn("from", requests[1])
        for r in requests:
            self.assertEqual((r["q"], r["sessionId"]), ("Orchid", "test"))
        self.assertEqual(requests[2]["to"], "2026-12-12T12:30:00+00:00")
        self.assertEqual([r["from"][11:16] for r in requests[3:]], ["11:00", "10:00", "07:00"])

    @patch("rest_client.request")
    def test_stop_after_eight_unique_hits(self, send):
        rows = [dict(self.hit, entryHash=f"{i:064x}") for i in range(8)]
        send.return_value = {"messages": rows}
        self.assertEqual(recall("Orchid", historical=True), rows)
        self.assertEqual(send.call_count, 3)

    def test_blank_query(self):
        with self.assertRaises(ValueError):
            recall("  ")


if __name__ == "__main__":
    unittest.main()
