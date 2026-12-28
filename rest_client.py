"""Local BUBU Brain REST example. Python 3.10+, standard library only."""
import argparse
import http.client
import json
import os
import time
from pathlib import Path
from urllib.parse import urlencode
from uuid import uuid4

from recall_context import CoverageError, reconstruct, record_id, select_candidates


MAX_RESPONSE_BYTES = 2 * 1024 * 1024


def request(path, body=None, *, _timeout=15, **params):
    config = Path(os.environ.get("BUBU_CTL_CONFIG", Path.home() / "bubu-microstack" / "ctl.env"))
    tokens = [s.partition("=")[2] for s in config.read_text(encoding="utf-8-sig").splitlines()
              if s.startswith("BUBU_CTL_TOKEN=")]
    if len(tokens) != 1 or not tokens[0]:
        raise CoverageError("Expected one BUBU_CTL_TOKEN in ctl.env")
    headers = {"X-UMEM-Internal-Token": tokens[0], "X-Tenant-ID": "default",
               "Content-Type": "application/json"}
    conn = http.client.HTTPConnection("127.0.0.1", int(os.getenv("UMEM_PORT", "18920")), timeout=min(15, _timeout))
    try:
        url = path + ("?" + urlencode(params) if params else "")
        data = None if body is None else json.dumps(body).encode()
        conn.request("GET" if body is None else "POST", url, data, headers)
        res = conn.getresponse()
        raw = res.read(MAX_RESPONSE_BYTES + 1)
        if len(raw) > MAX_RESPONSE_BYTES:
            raise CoverageError("Response exceeds client byte budget; narrow scope")
        if not 200 <= res.status < 300:
            raise CoverageError(f"{path}: HTTP {res.status}. Check the documented route and scope.")
        result = json.loads(raw)
        if not isinstance(result, dict) or result.get("success") is False or "error" in result:
            raise CoverageError(f"{path}: operation failed or response is malformed")
        return result
    finally:
        conn.close()


def recall(q, historical=False, session=None, *, anchor=None, refine=None, profile="lexical",
           start=None, end=None):
    """Without an explicit hash, list anchor candidates; never select by rank."""
    deadline = time.monotonic() + 30
    calls = 0

    def bounded_request(path, **params):
        nonlocal calls
        if time.monotonic() >= deadline or calls >= 12:
            raise CoverageError("Read budget exhausted")
        calls += 1
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise CoverageError("Read budget exhausted")
        result = request(path, _timeout=remaining, **params)
        if time.monotonic() >= deadline:
            raise CoverageError("Read budget exhausted")
        return result

    selection = select_candidates(bounded_request, q, historical=historical, session=session,
                                  refine=refine, start=start, end=end)
    if anchor is None:
        return selection
    matches = [row for row in selection["candidates"] if record_id(row) == anchor.lower()]
    if len(matches) != 1:
        raise CoverageError("Selected hash is not an available candidate in the current search")
    result = reconstruct(bounded_request, matches[0], q=refine or q, context=profile,
                         archive_search=selection["archive_search"], start=start, end=end)
    result["search_notes"] = selection["notes"]
    return result


def demo():
    # This command writes test data. Use a disposable profile only.
    sid = "demo-" + uuid4().hex
    print("Session:", sid, flush=True)
    session = {"sessionId": sid}
    request("/session/start", session)
    turn = dict(session, type="user", content="Orchid release approved " + sid,
                sourceId=sid + "-1", idempotencyKey=sid + "-1")
    receipt = request("/message", turn)
    key = receipt["entryHash"]
    print("Receipt:", key, flush=True)
    found = request("/lookup", entryHash=key, includeMessage="true", sessionId=sid)
    if not found["found"] or found["message"]["content"] != turn["content"]:
        raise CoverageError("Lookup did not confirm the expected content")
    request("/checkpoint", dict(session, content="Receipt checked " + sid))
    request("/session/end", dict(session, content="Demo complete " + sid))
    selection = recall("Orchid", session=sid)
    if not any(record_id(row) == key.lower() for row in selection["candidates"]):
        raise CoverageError("Receipt confirmed but search has not returned the entry")
    print("Lookup and lexical recall confirmed. Context retrieval was not tested.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["health", "demo", "recall"])
    parser.add_argument("query", nargs="?")
    parser.add_argument("--historical", action="store_true")
    parser.add_argument("--session")
    parser.add_argument("--anchor", help="Complete hash of a selected search candidate")
    parser.add_argument("--refine", help="An optional second, more precise search phrase")
    parser.add_argument("--from", dest="start", help="Explicit earliest RFC 3339 timestamp")
    parser.add_argument("--to", dest="end", help="Explicit latest RFC 3339 timestamp")
    parser.add_argument("--profile", choices=["native", "lexical", "archive-lexical"], default="lexical",
                        help="Use native or archive-lexical only after deployment-specific contract verification")
    args = parser.parse_args(argv)
    try:
        if args.action == "health":
            state = request("/health")
            print(state["status"])
        elif args.action == "demo":
            demo()
        elif args.query:
            data = recall(args.query, args.historical, args.session, anchor=args.anchor,
                          refine=args.refine, profile=args.profile, start=args.start, end=args.end)
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            parser.error("recall needs a query")
    except (CoverageError, ValueError, OSError, http.client.HTTPException, KeyError) as exc:
        parser.exit(2, f"Operation incomplete; coverage unknown: {type(exc).__name__}. Check route, scope and input.\n")


if __name__ == "__main__":
    main()
