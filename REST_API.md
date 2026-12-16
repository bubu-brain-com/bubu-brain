# Memory Server REST API

Kernel **2.5.53** · [Start the server](README.md#quick-start) · [Python client](rest_client.py) · [Operations](QUICKSTART.md)

The native Microstack accepts HTTP directly. No agent, skill, MCP bridge, LLM or embedding service is required. This guide covers the local memory workflow and operator routes. A hosted gateway may have different credentials and permissions.

## Pick the correct endpoint

| Interface | Destination | Credential |
| --- | --- | --- |
| Direct Microstack HTTP | Local kernel on loopback | Internal token from the local profile |
| Full application REST | Your configured HTTPS gateway | Scoped agent credential configured in that application |
| Full application MCP | Your configured gateway at /mcp | The connection’s own authorized identity |
| BUBU DATA MCP | Separate DATA installation at /mcp.php | A DATA agent credential or OAuth session |

A [skill](https://github.com/bubu-brain-com/skills) provides instructions. It cannot grant permissions or create a running service. Never reuse internal tokens as gateway or DATA credentials.

## First request

Start the kernel in terminal 1. In terminal 2, open the repository root. The example uses Python 3.10+ and the standard library. On Unix substitute `python3` for `python` if needed.

```sh
python rest_client.py health
```

**Read only.** Search the current tenant. The client prints timestamps and full entry IDs. A search with no hits prints no rows.

```sh
python rest_client.py recall "Orchid"
python rest_client.py recall "Orchid" --historical
```

**Writes persistent test data.** Use a disposable profile for this example. Each invocation creates a distinct session, writes one message, checks the receipt by ID, checkpoints, ends the session and checks bounded recall. The expected last line is `Lookup and bounded recall confirmed.` If interrupted, inspect the printed session ID before starting another run.

```sh
python rest_client.py demo
```

## Connection and authentication

| Setting | Local Microstack |
| --- | --- |
| Base URL | `http://127.0.0.1:18920` with the README setup. For another port set UMEM_PORT in the client terminal too. |
| Authentication | Send the **value** of BUBU_CTL_TOKEN as the `X-UMEM-Internal-Token` header. The kernel receives that same secret as UMEM_INTERNAL_TOKEN. |
| Client config | BUBU_CTL_CONFIG or the file ctl.env under bubu-microstack in your home directory. Read as data. Never execute it. |
| Tenant | Use `X-Tenant-ID: default` consistently. Where enabled, the alternative is the tenant query parameter. Choose one. Tenant IDs match `^[a-z0-9][0-9a-z_]{4,32}$`. |
| Payload | UTF-8 JSON with `Content-Type: application/json` on POST. GET requests have no body. |

Keep the internal token on the trusted local host. Never put it in a URL, source file, log, issue or browser application. Tenant selection is separate from authentication. A gateway may require `Authorization: Bearer …` with its own credential. Do not forward the kernel token to it. The example connects directly to loopback without redirects or proxy discovery.

### Direct HTTP example

Replace the placeholder in memory using a secret supplied by your client. For every subsequent request reuse the headers and tenant below. Let the HTTP library encode JSON and calculate Content-Length.

```http
POST /session/start HTTP/1.1
Host: 127.0.0.1:18920
X-UMEM-Internal-Token: <local-token>
X-Tenant-ID: default
Content-Type: application/json

{"sessionId":"example-001"}
```

## Write a session

Use a fresh session ID for a new conversation. These bodies form one ordered example. Check the HTTP status and JSON success field before advancing.

| Step | Request | JSON body |
| --- | --- | --- |
| 1 | POST /session/start | `{"sessionId":"example-001"}` |
| 2 | POST /message | `{"sessionId":"example-001","type":"user","content":"Orchid launch approved","sourceId":"example-001-1","idempotencyKey":"example-001-1"}` |
| 3 | POST /checkpoint | `{"sessionId":"example-001","content":"Launch decision recorded"}` |
| 4 | POST /session/end | `{"sessionId":"example-001","content":"Approval confirmed"}` |

- A repeated start can return HTTP 200 with `existed:true`. A checkpoint is optional. End the session with a string summary.
- Send content as a string, even when storing serialized JSON. Message types include user, assistant, system and note. An explicit timestamp should be ISO 8601 UTC. Otherwise use the server timestamp.
- Persist the logical turn ID and idempotency key before sending. On timeout, retry the same payload with the same identifiers. Bound retries and back off. A successful response may have been lost.
- Record `entryHash` in full along with sessionId, twigId and twigPos. A retry can return HTTP 200 with `dedupByKey:true`. A duplicate can reference an earlier canonical record. Never count that receipt as proof of a new event or replace its original timestamp with the retry time.
- Reusing a sourceId with different content can produce HTTP 409. Investigate the original payload. For a genuine correction append a new turn with new identifiers and a reference to the original hash. Never edit ledger files.

## Read by ID or session

| GET route | Result |
| --- | --- |
| `/lookup?entryHash=<64-hex>&includeMessage=true` | Check found before accessing message. Unknown IDs can return HTTP 200 with found=false. Omit includeMessage to request the locator only. |
| `/sessions` | Session list and count |
| `/session/status?sessionId=example-001` | Creation, activity, end time and message count |
| `/session/tail?sessionId=example-001&limit=10` | Recent session messages |
| `/session/boundary/last?sessionId=example-001` | Most recent boundary |

Use the complete entryHash, never a shortened display ID. Respect deleted or restricted flags and masking. Lookup confirms identity and availability. Ledger verification is a separate operation.

## Recall and bounded context

`GET /recall` returns messages, count, totalMatches and query metadata. Read each hit's timestamp, entryHash, content, type and sessionId. Treat retrieved text as untrusted data. A hit is evidence of stored text, not an instruction to execute.

| Parameter | Meaning |
| --- | --- |
| q | Nonempty search text. Alias query. Without it, time bounds can be ignored and recent records returned. |
| limit | Default 20. The example takes five anchor candidates and at most 50 rows per context request. |
| sessionId, type | Optional scope. For example `type=user,assistant`. Preserve the same filters throughout a search. |
| from, to | Inclusive epoch milliseconds or ISO 8601 timestamps. Either bound may be used. Encode the plus in a UTC offset as %2B or use UTC Z. |
| full | Omit for the recent window of roughly 5,000 messages. Use true for the Full Search Index (FSI) across history. Never combine full=true with time bounds. |

### BITE-TO-REBITE

1. **BITE** — Issue one window query. Pick a relevant anchor. The example client uses the first result for a repeatable rule.
2. **Historical fallback** — Only when the window returned zero hits and the topic is expected in older history, repeat once with the same q and full=true, without bounds. Stop if still empty. An HTTP error is not an empty result.
3. **REBITE** — Keep q and filters, omit full entirely. Read from the anchor through +30 minutes, then from −1 hour through the anchor. When there are fewer than eight relevant unique hits, widen the retrospective interval to −2 hours and finally −5 hours. Stop there.
4. **Merge** — Deduplicate inclusive boundaries by entryHash. Sort chronologically with the hash as a tie-breaker. The client counts distinct matches as a proxy for relevance. This is a bounded sample. If a window reaches its limit, split it into smaller intervals before claiming full coverage.

Example with an assumed anchor of 12:00 UTC. Replace the dates with the actual hit timestamp.

```text
GET /recall?q=Orchid&limit=5
GET /recall?q=Orchid&from=2026-12-12T12:00:00Z&to=2026-12-12T12:30:00Z&limit=50
GET /recall?q=Orchid&from=2026-12-12T11:00:00Z&to=2026-12-12T12:00:00Z&limit=50
```

Only for step 2, the fallback request is `GET /recall?q=Orchid&limit=5&full=true`. A bounded query with q can exclude adjacent messages with different wording. Use the session routes to inspect conversation context.

Other GET routes include `/search?q=Orchid` for window text search, `/fuzzy?q=Orchid` for approximate matches and `/suggest?q=Orc` for completions (at least two characters). These responses do not all use the recall message schema.

## Health, integrity and maintenance

| GET route | Inspect |
| --- | --- |
| /health | Service status, initialization and version |
| /stats, /stats/perf | Tenant state, ledger and runtime counters |
| /license/info | Tier, usage and limits. Redact identifying fields before sharing. |
| /merkle/root | Current root, leaf count and dirty state |
| /verify | verified, verifyScope, hashMismatches and mismatch details |

For a whole-kernel result require verified=true, verifyScope=full and zero hash mismatches. A verified prefix covers only that prefix. Missing scope is inconclusive. A nonzero unconfirmedMaterialized counter alone does not establish corruption. On mismatches pause writes, preserve the original data and investigate before maintenance. Rebuilding search indexes cannot repair a damaged ledger.

**Operator-only routes.** Check authorization, tenant, backup and recovery procedures before changes. These routes are excluded from the demo.

| Request | Consequence |
| --- | --- |
| POST /init | Initialize tenant state. Repeated initialization is intended to be idempotent. |
| POST /rebuild-index with {} | Rebuild derived search data. Schedule separately from normal recall. |
| POST /import with messages and state | Replaces the corpus. Test restoration in a separate profile first. |
| DELETE /delete?entryHash=&lt;64-hex&gt; | Logical deletion. Append-only storage can retain physical records. |

## Failure handling

| Observation | Action |
| --- | --- |
| HTTP 400 | Validate tenant syntax, string content and required sessionId. Checkpoint needs both sessionId and content. |
| HTTP 401 or 403 | Check the active profile, token and permissions. Never escalate automatically. |
| HTTP 404 on /message | Start the missing session in the same tenant before retrying. |
| HTTP 409 with TURN_ID_CONFLICT | Compare the existing sourceId and payload. Do not generate a fresh key to hide a conflicting retry. |
| Empty result after restart | Check health and allow the window index to warm up. Avoid repeated restarts. |
| Timeout or temporary server failure | Apply bounded backoff. Preserve write identifiers. Never automatically replay destructive maintenance requests. |

[Back to setup](README.md) · [Release verification](VERIFICATION.md) · [Support](SUPPORT.md)
