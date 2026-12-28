"""Synthetic, fully offline contract tests; never contacts any live core."""
import unittest
from unittest.mock import Mock

from recall_context import CoverageError, instant, page as checked_page, reconstruct, select_candidates


def entry(key, timestamp="2026-01-02T09:00:00Z", session="demo-example", content="Proposal"):
    return {"entryHash": key * 64, "timestamp": timestamp, "sessionId": session,
            "type": "user", "content": content}


def page(rows, total=None):
    return {"messages": rows, "count": len(rows),
            "totalMatches": len(rows) if total is None else total}


class CandidateTests(unittest.TestCase):
    def test_select_is_not_first_hit(self):
        decoy, actual = entry("a"), entry("b", content="Decision")
        send = Mock(return_value=page([decoy, actual]))
        result = select_candidates(send, "export")
        self.assertEqual(result["candidates"], [decoy, actual])
        self.assertNotIn("anchor", result)

    def test_real_miss_can_search_archive_once(self):
        send = Mock(side_effect=[page([]), page([entry("a")])])
        result = select_candidates(send, "export", historical=True)
        self.assertTrue(result["archive_search"])
        self.assertEqual(send.call_count, 2)
        self.assertNotIn("full", send.call_args_list[0].kwargs)
        self.assertEqual(send.call_args.kwargs["full"], "true")
        self.assertNotIn("from", send.call_args.kwargs)

    def test_missing_counts_not_miss(self):
        send = Mock(return_value={"messages": []})
        result = select_candidates(send, "export", historical=True)
        self.assertFalse(result["archive_search"])
        self.assertTrue(result["notes"])
        self.assertEqual(send.call_count, 1)

    def test_empty_page_with_nonzero_total_not_miss(self):
        send = Mock(return_value=page([], 4))
        result = select_candidates(send, "export", historical=True)
        self.assertFalse(result["archive_search"])
        self.assertIn("Candidate set truncated", result["notes"])
        self.assertEqual(send.call_count, 1)

    def test_timeout_not_miss(self):
        send = Mock(side_effect=TimeoutError())
        with self.assertRaises(TimeoutError):
            select_candidates(send, "export", historical=True)
        self.assertEqual(send.call_count, 1)

    def test_explicit_bounds_never_trigger_unbounded_fallback(self):
        send = Mock(return_value=page([]))
        result = select_candidates(send, "export", historical=True,
                                   start="2026-01-02T08:00:00Z", end="2026-01-02T09:00:00Z")
        self.assertFalse(result["archive_search"])
        self.assertEqual(send.call_count, 1)
        self.assertEqual(send.call_args.kwargs["from"], "2026-01-02T08:00:00Z")
        self.assertEqual(result["search_status"], "scoped_miss")

    def test_clipping_and_one_refinement(self):
        send = Mock(side_effect=[page([entry("a")], 7), page([entry("b")])])
        result = select_candidates(send, "export", refine="approved")
        self.assertEqual(len(result["candidates"]), 2)
        self.assertIn("Candidate set truncated", result["notes"])
        self.assertEqual(send.call_count, 2)

    def test_reject_out_of_scope(self):
        send = Mock(return_value=page([entry("a", session="other")]))
        with self.assertRaises(CoverageError):
            select_candidates(send, "export", session="demo-example")


class ContextTests(unittest.TestCase):
    def setUp(self):
        self.anchor = entry("a")
        self.reply = entry("b", "2026-01-02T09:15:00Z", content="Agreed")
        self.lookup = {"found": True, "message": self.anchor}

    def test_keyword_free_and_inclusive_dedup(self):
        send = Mock(side_effect=[self.lookup, page([self.anchor, self.reply]),
                                 page([self.anchor]), page([self.anchor]), page([self.anchor])])
        result = reconstruct(send, self.anchor, q="export")
        self.assertEqual(result["records"], [self.anchor, self.reply])
        for call in send.call_args_list[1:]:
            self.assertEqual(call.args[0], "/time/window")
            self.assertNotIn("q", call.kwargs)
            self.assertEqual(call.kwargs["sessionId"], "demo-example")
        self.assertEqual(len(result["windows"]), 4)

    def test_native_count_only_shape_is_partial(self):
        # Observed against the released Windows 2.5.53 kernel.
        send = Mock(side_effect=[self.lookup, {"count": 2, "messages": [self.anchor, self.reply]}]
                    + [{"count": 1, "messages": [self.anchor]}] * 3)
        result = reconstruct(send, self.anchor, q="export")
        self.assertEqual(result["records"], [self.anchor, self.reply])
        self.assertEqual(result["coverage"], "partial")
        self.assertFalse(result["windows"][0]["counters_known"])

    def test_native_count_only_mismatch_rejected(self):
        with self.assertRaises(CoverageError):
            checked_page({"count": 2, "messages": [self.anchor]}, "native window", 50)

    def test_invalid_total_without_count_rejected(self):
        with self.assertRaises(CoverageError):
            checked_page({"totalMatches": 0, "messages": [self.anchor]}, "native window", 50)

    def test_over_limit_response_fails_closed(self):
        # The released kernel returned 2 messages for limit=1. A response
        # exceeding the client limit is rejected before being presented.
        with self.assertRaises(CoverageError):
            checked_page({"count": 2, "messages": [self.anchor, self.reply]}, "native window", 1)
        send = Mock(side_effect=[self.lookup, {"count": 51, "messages": [self.anchor] * 51}])
        with self.assertRaisesRegex(CoverageError, "returned more"):
            reconstruct(send, self.anchor, q="export")
        self.assertEqual(send.call_count, 2)

    def test_lexical_profile_is_partial(self):
        send = Mock(side_effect=[self.lookup] + [page([self.anchor])] * 4)
        result = reconstruct(send, self.anchor, q="export", context="lexical")
        self.assertEqual(result["coverage"], "partial")
        for call in send.call_args_list[1:]:
            self.assertEqual(call.args[0], "/recall")
            self.assertEqual(call.kwargs["q"], "export")
            self.assertNotIn("full", call.kwargs)

    def test_archive_never_reads_recent_neighbors_by_default(self):
        send = Mock(return_value=self.lookup)
        result = reconstruct(send, self.anchor, q="export", archive_search=True)
        self.assertEqual(send.call_count, 1)
        self.assertEqual(result["coverage"], "partial")
        self.assertEqual(result["records"], [self.anchor])
        self.assertEqual(send.call_args.kwargs["sessionId"], "demo-example")

    def test_explicit_archive_bound_profile_keeps_full_on_each_arm(self):
        send = Mock(side_effect=[self.lookup] + [page([self.anchor])] * 4)
        result = reconstruct(send, self.anchor, q="export", context="archive-lexical", archive_search=True)
        self.assertEqual(result["coverage"], "partial")
        for call in send.call_args_list[1:]:
            self.assertEqual(call.args[0], "/recall")
            self.assertEqual(call.kwargs["full"], "true")
            self.assertIn("from", call.kwargs)
            self.assertIn("to", call.kwargs)

    def test_clip_is_reported(self):
        send = Mock(side_effect=[self.lookup, page([self.anchor], 7)] + [page([self.anchor])] * 3)
        result = reconstruct(send, self.anchor, q="export")
        self.assertEqual(result["coverage"], "partial")
        self.assertTrue(result["windows"][0]["clipped"])

    def test_masked_neighbor_is_not_presented(self):
        masked = dict(self.reply, restricted=True)
        send = Mock(side_effect=[self.lookup, page([masked])] + [page([self.anchor])] * 3)
        result = reconstruct(send, self.anchor, q="export")
        self.assertEqual(result["records"], [self.anchor])
        self.assertEqual(result["coverage"], "partial")

    def test_invalid_time_rejected(self):
        with self.assertRaises(CoverageError):
            instant("2026-01-02")
        with self.assertRaises(CoverageError):
            instant("2026-02-31T12:00:00Z")

    def test_out_of_bounds_fails_closed(self):
        send = Mock(side_effect=[self.lookup, page([entry("b", "2026-01-02T11:00:00Z")])])
        with self.assertRaises(CoverageError):
            reconstruct(send, self.anchor, q="export")
        self.assertEqual(send.call_count, 2)

    def test_wrong_session_fails_closed(self):
        send = Mock(side_effect=[self.lookup, page([entry("b", session="other")])])
        with self.assertRaises(CoverageError):
            reconstruct(send, self.anchor, q="export")

    def test_lookup_failure_stops(self):
        send = Mock(return_value={"found": False})
        with self.assertRaises(CoverageError):
            reconstruct(send, self.anchor, q="export")
        self.assertEqual(send.call_count, 1)

    def test_context_never_expands_beyond_explicit_range(self):
        send = Mock(side_effect=[self.lookup] + [page([self.anchor])] * 4)
        reconstruct(send, self.anchor, q="export",
                    start="2026-01-02T08:55:00Z", end="2026-01-02T09:05:00Z")
        for call in send.call_args_list[1:]:
            self.assertGreaterEqual(instant(call.kwargs["from"]), instant("2026-01-02T08:55:00Z"))
            self.assertLessEqual(instant(call.kwargs["to"]), instant("2026-01-02T09:05:00Z"))
        self.assertEqual(send.call_count, 3)  # lookup + two unique clipped intervals


class GapTests(unittest.TestCase):
    def test_nanosecond_and_offset(self):
        from datetime import timedelta
        from recall_context import utc_string
        a = instant("2026-01-02T09:00:00.123456558Z")
        b = instant("2026-01-02T10:00:00.123456559+01:00")
        self.assertLess(a, b)
        self.assertEqual(utc_string(a + timedelta(seconds=1)), "2026-01-02T09:00:01.123456558Z")
        for value in ("2026-01-02T09:00:00", "2026-01-02T09:00:00+00:60",
                      "2026-01-02T09:00:00.1234567890Z"):
            with self.assertRaises(CoverageError):
                instant(value)

    def test_error_not_miss(self):
        with self.assertRaises(CoverageError):
            checked_page(dict(page([]), error="failure"), "search")
    
    def test_canonical_conflicts(self):
        anchor = entry("a")
        for change in ({"type": "assistant"}, {"content": "other"}):
            send = Mock(return_value={"found": True, "message": dict(anchor, **change)})
            with self.assertRaises(CoverageError):
                reconstruct(send, anchor, q="export")

if __name__ == "__main__":
    unittest.main()
