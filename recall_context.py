"""Read-only, transport-independent retrieval policy for the BUBU REST example.

The request function is supplied by the existing local REST client. No secrets,
network discovery, writes, or implicit permission changes occur in this module.
"""
import re
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass


HASH = re.compile(r"[0-9a-fA-F]{64}\Z")
RFC3339 = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})\Z"
)


class CoverageError(ValueError):
    """Malformed or unconfirmed evidence; not an empty search."""


@dataclass(frozen=True, order=True)
class Instant:
    second: datetime
    nanos: int

    def __add__(self, delta):
        if not isinstance(delta, timedelta):
            return NotImplemented
        carry, nanos = divmod(self.nanos + delta.microseconds * 1000, 10**9)
        return Instant(self.second + timedelta(days=delta.days, seconds=delta.seconds + carry), nanos)

    def __sub__(self, delta):
        if not isinstance(delta, timedelta):
            return NotImplemented
        return self + (-delta)


def instant(value):
    if not isinstance(value, str) or not RFC3339.fullmatch(value):
        raise CoverageError("Expected RFC 3339 timestamp with offset")
    parts = re.fullmatch(r"(.*?:\d{2})(?:\.(\d{1,9}))?(Z|[+-]\d{2}:\d{2})", value)
    if not parts:
        raise CoverageError("Unsupported timestamp precision (maximum nine digits)")
    base, fraction, offset = parts.groups()
    if offset != "Z" and (int(offset[1:3]) > 23 or int(offset[4:]) > 59 or offset == "-00:00"):
        raise CoverageError("Invalid or unknown UTC offset")
    try:
        second = datetime.fromisoformat(base + offset.replace("Z", "+00:00")).astimezone(timezone.utc)
        return Instant(second, int((fraction or "").ljust(9, "0")))
    except (ValueError, OverflowError) as exc:
        raise CoverageError("Invalid timestamp") from exc


def utc_string(value):
    fraction = ("." + f"{value.nanos:09d}".rstrip("0")) if value.nanos else ""
    return value.second.isoformat().replace("+00:00", fraction + "Z")


def checked_bounds(start=None, end=None):
    lo = instant(start) if start is not None else None
    hi = instant(end) if end is not None else None
    if lo is not None and hi is not None and lo > hi:
        raise CoverageError("Reversed bounds")
    return lo, hi


def record_id(row):
    key = row.get("entryHash")
    if not isinstance(key, str) or not HASH.fullmatch(key):
        raise CoverageError("Missing complete entry hash")
    return key.lower()


def page(response, label, requested_limit=None):
    if not isinstance(response, dict) or response.get("success") is False or "error" in response:
        raise CoverageError(f"{label}: unsuccessful or malformed response")
    rows = response.get("messages")
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise CoverageError(f"{label}: unsupported response schema")
    count, total = response.get("count"), response.get("totalMatches")
    # Native 2.5.53 time/window returns count without totalMatches.
    # Validate a supplied counter independently; absence of a total never
    # establishes coverage. Do not rely on the server to enforce the limit.
    if "count" in response and (type(count) is not int or count != len(rows)):
        raise CoverageError(f"{label}: inconsistent count")
    if "totalMatches" in response and (type(total) is not int or total < len(rows)):
        raise CoverageError(f"{label}: inconsistent totalMatches")
    if requested_limit is not None and len(rows) > requested_limit:
        raise CoverageError(f"{label}: returned more than requested limit; use a narrower scope")
    known = type(count) is int and type(total) is int
    return rows, known, known and count < total


def same_record(left, right):
    return (left.get("sessionId") == right.get("sessionId")
            and instant(left.get("timestamp")) == instant(right.get("timestamp"))
            and isinstance(left.get("content"), str) and left.get("content") == right.get("content")
            and isinstance(left.get("type"), str) and left.get("type") == right.get("type"))


def usable(row):
    return not any(row.get(flag) for flag in ("deleted", "restricted", "masked"))


def select_candidates(send, q, *, historical=False, session=None, refine=None,
                      start=None, end=None):
    """Return candidate records, not an automatically selected anchor."""
    if not isinstance(q, str) or not q.strip():
        raise ValueError("A nonempty query is required")
    if refine is not None and (not isinstance(refine, str) or not refine.strip() or refine == q):
        raise ValueError("Refinement must be a different nonempty query")
    filters = {"sessionId": session} if session else {}
    lo, hi = checked_bounds(start, end)
    if lo is not None:
        filters["from"] = utc_string(lo)
    if hi is not None:
        filters["to"] = utc_string(hi)
    candidates, notes = {}, []
    archive = False

    def search(query, full=False):
        params = dict(filters, q=query, limit=5)
        if full:
            params["full"] = "true"
        rows, known, clipped = page(send("/recall", **params), "Candidate search", params["limit"])
        if not known:
            notes.append("Search counters missing; coverage unknown")
        if clipped:
            notes.append("Candidate set truncated")
        for row in rows:
            if session and row.get("sessionId") != session:
                raise CoverageError("Candidate outside requested session")
            t = instant(row.get("timestamp"))
            if (lo is not None and t < lo) or (hi is not None and t > hi):
                raise CoverageError("Candidate outside requested time bounds")
            key = record_id(row)
            if usable(row):
                if key in candidates and not same_record(candidates[key], row):
                    raise CoverageError("Conflicting candidate representations")
                candidates[key] = row
            else:
                notes.append("Unavailable record omitted")
        return rows, known and not clipped and not rows

    _, clean_miss = search(q)
    if refine is not None:
        # A caller may explicitly choose one better phrase, without a loop.
        _, refined_miss = search(refine)
        clean_miss = clean_miss and refined_miss
    # A missing counter or transport error is not an authoritative empty result.
    # Only one full-index fallback per invocation.
    if historical and clean_miss and lo is None and hi is None:
        archive = True
        _, clean_miss = search(refine or q, full=True)
    if historical and (lo is not None or hi is not None):
        notes.append("Explicit date bounds prevent unbounded archive fallback")
    status = ("partial" if notes else "candidates") if candidates else (
        "scoped_miss" if clean_miss else "unknown")
    return {"candidates": list(candidates.values()), "archive_search": archive,
            "search_status": status, "notes": notes}


def reconstruct(send, anchor, *, q, context="native", archive_search=False,
                start=None, end=None):
    """Inspect one authorized session around an explicitly selected anchor.

    Returns records and coverage notes, never an inferred decision. Native time
    requests are keyword-free; lexical requests are explicitly partial.
    """
    if context not in ("native", "lexical", "archive-lexical"):
        raise ValueError("Unknown context profile")
    if context == "archive-lexical" and not archive_search:
        raise CoverageError("Archive context requires an explicit historical anchor")
    if not isinstance(q, str) or not q.strip():
        raise ValueError("A nonempty query is required")
    anchor_id = record_id(anchor)
    session = anchor.get("sessionId")
    if not isinstance(session, str) or not session:
        raise CoverageError("Anchor is missing its session; cannot scope context")
    t = instant(anchor.get("timestamp"))
    lo, hi = checked_bounds(start, end)
    if (lo is not None and t < lo) or (hi is not None and t > hi):
        raise CoverageError("Anchor outside requested date range")
    if not usable(anchor):
        raise CoverageError("Anchor content unavailable")
    found = send("/lookup", entryHash=anchor_id, includeMessage="true", sessionId=session)
    if not isinstance(found, dict) or found.get("found") is not True or "error" in found or found.get("success") is False:
        raise CoverageError("Anchor lookup did not confirm availability")
    canonical = found.get("message")
    if (not isinstance(canonical, dict) or not usable(found) or not usable(canonical)
            or record_id(canonical) != anchor_id
            or canonical.get("sessionId") != session
            or not same_record(anchor, canonical)):
        raise CoverageError("Anchor lookup provenance differs or is incomplete")

    rows = {anchor_id: canonical}
    notes = []
    windows = []
    seen_bounds = set()
    if context in ("lexical", "archive-lexical"):
        notes.append("Keyword-filtered context only; replies may be missing")
    if archive_search:
        notes.append("Historical anchor: keyword-free routes cover only the recent index")
        if context != "archive-lexical":
            # Never mistake recent lexical/chronological results for the archive.
            return {"records": [canonical], "windows": [], "notes": notes,
                    "coverage": "partial"}
        notes.append("Archive lexical mode requires previously confirmed deployment support")

    def bounded(start, end):
        start = max(start, lo) if lo is not None else start
        end = min(end, hi) if hi is not None else end
        if start > end:
            raise CoverageError("Reversed bounds")
        key = (start, end)
        if key in seen_bounds:
            return
        seen_bounds.add(key)
        params = {"from": utc_string(start), "to": utc_string(end),
                  "sessionId": session, "limit": 50}
        route = "/time/window" if context == "native" else "/recall"
        if context in ("lexical", "archive-lexical"):
            params["q"] = q
        if context == "archive-lexical":
            params["full"] = "true"
        current, known, clipped = page(send(route, **params), "Context window", params["limit"])
        # Fail closed on routing or time defects; never display out-of-scope text.
        for row in current:
            if row.get("sessionId") != session:
                raise CoverageError("Context record outside requested session")
            time = instant(row.get("timestamp"))
            if not start <= time <= end:
                raise CoverageError("Context record outside requested bounds")
            key = record_id(row)
            if not usable(row):
                notes.append("Unavailable record omitted")
                continue
            if key in rows and not same_record(rows[key], row):
                raise CoverageError("Conflicting representations of one entry")
            if key not in rows:
                rows[key] = row
        if not known:
            notes.append("Window total/coverage metadata missing; coverage unknown")
        if clipped or len(current) >= params["limit"]:
            clipped = True
            notes.append("Window may be clipped; inspect a supported smaller interval or page")
        windows.append({"from": params["from"], "to": params["to"],
                        "returned": len(current), "clipped": clipped,
                        "counters_known": known})

    bounded(t, t + timedelta(minutes=30))
    for hours in (1, 2, 5):
        bounded(t - timedelta(hours=hours), t)
        if len(rows) >= 8:
            # A bounded sample-size heuristic, not evidence that the question
            # is answered. The caller must assess the actual records.
            break
    ordered = sorted(rows.values(), key=lambda row: (instant(row["timestamp"]), record_id(row)))
    return {"records": ordered, "windows": windows, "notes": list(dict.fromkeys(notes)),
            "coverage": "partial" if notes else "bounded-sample"}
