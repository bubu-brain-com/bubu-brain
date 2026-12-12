"""Local BUBU Brain REST example. Python 3.10+, standard library only."""
import argparse
import http.client
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from uuid import uuid4


def request(path, body=None, **params):
    config = Path(os.environ.get("BUBU_CTL_CONFIG", Path.home() / "bubu-microstack" / "ctl.env"))
    tokens = [s.partition("=")[2] for s in config.read_text(encoding="utf-8-sig").splitlines()
              if s.startswith("BUBU_CTL_TOKEN=")]
    if len(tokens) != 1 or not tokens[0]:
        raise SystemExit("Expected one BUBU_CTL_TOKEN in ctl.env")
    headers = {"X-UMEM-Internal-Token": tokens[0], "X-Tenant-ID": "default",
               "Content-Type": "application/json"}
    conn = http.client.HTTPConnection("127.0.0.1", int(os.getenv("UMEM_PORT", "18920")), timeout=15)
    try:
        url = path + ("?" + urlencode(params) if params else "")
        data = None if body is None else json.dumps(body).encode()
        conn.request("GET" if body is None else "POST", url, data, headers)
        res = conn.getresponse()
        raw = res.read()
        if not 200 <= res.status < 300:
            raise SystemExit(f"{path}: HTTP {res.status}. See REST_API.md before retrying.")
        result = json.loads(raw)
        if isinstance(result, dict) and result.get("success") is False:
            raise SystemExit(f"{path}: operation failed")
        return result
    finally:
        conn.close()


def recall(q, historical=False, session=None):
    if not q.strip():
        raise ValueError("A nonempty query is required")
    filters = {"q": q}
    if session:
        filters["sessionId"] = session
    hits = request("/recall", limit=5, **filters)["messages"]
    if not hits and historical:
        hits = request("/recall", limit=5, full="true", **filters)["messages"]
    if not hits:
        return []
    anchor = hits[0]
    t = datetime.fromisoformat(anchor["timestamp"].replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("Missing UTC offset")
    t = t.astimezone(timezone.utc)
    rows = {anchor["entryHash"]: anchor}

    def window(start, end):
        bounds = {"from": start.isoformat(), "to": end.isoformat()}
        page = request("/recall", limit=50, **filters, **bounds)
        for row in page["messages"]:
            rows[row["entryHash"]] = row

    window(t, t + timedelta(minutes=30))
    for hours in (1, 2, 5):
        window(t - timedelta(hours=hours), t)
        if len(rows) >= 8:
            break
    return sorted(rows.values(), key=lambda row: (
        datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00")), row["entryHash"]))


def demo():
    sid = "demo-" + uuid4().hex
    print("Session:", sid, flush=True)
    session = {"sessionId": sid}
    request("/session/start", session)
    turn = dict(session, type="user", content="Orchid release approved " + sid,
                sourceId=sid + "-1", idempotencyKey=sid + "-1")
    receipt = request("/message", turn)
    key = receipt["entryHash"]
    print("Receipt:", key, flush=True)
    found = request("/lookup", entryHash=key, includeMessage="true")
    if not found["found"] or found["message"]["content"] != turn["content"]:
        raise SystemExit("Lookup did not confirm the expected content")
    request("/checkpoint", dict(session, content="Receipt checked " + sid))
    request("/session/end", dict(session, content="Demo complete " + sid))
    if not any(r["entryHash"] == key for r in recall("Orchid", session=sid)):
        raise SystemExit("Receipt confirmed but search has not returned the entry")
    print("Lookup and bounded recall confirmed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["health", "demo", "recall"])
    parser.add_argument("query", nargs="?")
    parser.add_argument("--historical", action="store_true")
    args = parser.parse_args()
    if args.action == "health":
        print(request("/health")["status"])
    elif args.action == "demo":
        demo()
    elif args.query:
        for item in recall(args.query, args.historical):
            print(item["timestamp"], item["entryHash"])
    else:
        parser.error("recall needs a query")
