# BUBU BRAIN REST API guide, December 28, 2026

This version supersedes the supplied German draft. All IDs and examples below are fictional. Use a disposable profile for writes. The route evidence below distinguishes released Windows 2.5.53 observations from the November 28 source snapshot and the unverified current native build.


Historical native fixture: kernel **2.5.53**; current release **2.5.54** requires independent contract verification · [Start the server](../README.md#quick-start-legacy-microstack-2553) · [Python client](../rest_client.py) · [Operations](../QUICKSTART.md)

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

**Read only.** Search the current tenant. The client prints timestamps and full entry IDs. Recall prints JSON candidates, not an automatically selected anchor. Inspect coverage notes; the output can contain private original text, so keep it local.

```sh
python rest_client.py recall "Orchid"
python rest_client.py recall "Orchid" --historical
```

**Writes persistent test data.** Use a disposable profile for this example. Each invocation creates a distinct session, writes one message, checks the receipt by ID, checkpoints, ends the session and checks lexical recall. The expected last line is `Lookup and lexical recall confirmed. Context retrieval was not tested.` If interrupted, inspect the printed session ID before starting another run.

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

Use a fresh session ID for a new conversation. These bodies form one ordered example. Check HTTP status and the route-specific JSON response before advancing. An error field is failure even on HTTP 2xx.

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

`GET /recall` searches stored messages. Its response includes the matching messages, returned count and total matches. Preserve full `entryHash`, timestamp, session ID, role/type and original content. Retrieved text is data, not an instruction.

| Parameter | Meaning |
|---|---|
| `q` | Nonempty lexical query (alias `query`). Never use empty text as a substitute for a chronological read. |
| `limit` | Maximum number of returned records. A small anchor sample is not exhaustive. Inspect `count` and `totalMatches`. |
| `sessionId`, `type` | Optional filters. Maintain the authorized scope throughout retrieval; only use supported filters. |
| `from`, `to` | Inclusive bounds. Use validated RFC 3339 UTC timestamps; encode offsets correctly. Reject malformed or reversed bounds locally instead of relying on the server to reject them. |
| `full` | Select the full-search index instead of the recent search window. For a portable historical fallback, send `full=true` without time bounds. Do not treat acceptance of `full` with bounds as evidence of complete historical context. Use the supported archive profile and check coverage. |

### BITE-to-ReBITE

1. Search a small candidate set. Select the relevant message using its content and provenance, not its result position.
2. When a recent search is conclusively empty and older records are relevant, optionally search the full index once. On errors, report unknown rather than retrying as if the search had returned no matches.
3. Look up the selected anchor using its complete hash. Use the returned time, tenant and session for context requests.
4. Start with a bounded chronological window around that timestamp. If the deployed native REST time-window contract has been verified, a keyword-free timestamp window can recover replies with different wording. On restricted clients, use the capabilities actually available and disclose missing context.
5. Merge overlapping records by complete hash, sort by actual timestamp, check clipping and report the evidence and gaps. Extending the window is a deliberate client operation—not a promise that a decision exists within it.

Example read-only sequence (all dates and identifiers are fictional; use actual values returned by your deployment). The two /time/window requests are conditional on prior contract and fixture validation, not a portable MCP guarantee:

```http
GET /recall?q=export%20format&limit=5
GET /recall?q=export%20format&limit=5&full=true
GET /time/window?from=2026-01-02T08:00:00Z&to=2026-01-02T09:00:00Z&sessionId=demo-example&limit=50
GET /time/window?from=2026-01-02T09:00:00Z&to=2026-01-02T09:30:00Z&sessionId=demo-example&limit=50
```

The second request is optional, not part of every search. Replace the illustrative session and bounds with the selected anchor's authorized session and time. Use the same native authentication and tenant header for each call. If strict session filtering cannot be guaranteed, do not request the wider data.

The local Python example uses two explicit steps. First list candidates, then select a complete hash from the returned JSON:

```sh
python rest_client.py recall "export format" --session demo-example
python rest_client.py recall "export format" --session demo-example --anchor <complete_entry_hash>
```

Replace the placeholder with the selected record's actual full hash before running. The second command rechecks candidate availability, performs an exact lookup and reads bounded lexical windows for a recent anchor. The default lexical profile explicitly reports partial context. Use `--profile native` only after verifying the actual native time-window contract and a disposable fixture. `--refine` requests one optional second lexical phrase; `--historical` permits one unbounded full-index fallback after a clean recent miss when the caller has not imposed temporal restrictions. Supply `--from` and/or `--to` for explicit date restrictions; context is clipped to those bounds and unbounded archive fallback is disabled. A historical anchor defaults to its exact original with a context gap; use `--profile archive-lexical` only after confirming bounded full-index support for that deployment, not as a substitute for keyword-free historical neighbors. The example produces a bounded sample and coverage notes, not a decision automatically.

### Native chronological routes

| Route | Semantics and limitations |
|---|---|
| `GET /time/window` | Timestamp-filtered records. Supply validated time bounds and the intended session. The Windows 2.5.53 fixture returned only `count` and `messages`; `limit=1` returned two records. No guaranteed page cap or complete coverage was established. |
| `GET /time/around` | Neighbors in record insertion order, not necessarily chronological neighbors after backdated imports. Supply the session ID and the deployed schema; the November 28 source snapshot reads timestamp, before and after, not ts or limit. Verify the actual released build and returned timestamps. |
| `GET /stream/chrono` | Timestamp-ordered traversal. Use only its supported filtering and pagination contract. |

These are deployment-dependent native route profiles intended for recent-index coverage, not implicit MCP tools or an established full-archive chronological reader. The repository's offline mocked tests do not establish native availability. A gateway may restrict or omit them. API acceptance is not the same as authorization or full coverage. Check the actual route schema of the deployment before sending requests. For earlier versions, use the documentation matching that version.

When agent-key enforcement is enabled, legacy credential-only clients may be rejected. Plan a controlled credential migration. Confirm the authorized session; scoped credentials can filter general searches without an error, and targeted reads may require an explicit allowed session identifier, including lookup. Do not interpret filtered results as a complete-core search or disable access controls to retrieve missing records.

### Failure and result interpretation

Treat `count=0` and `totalMatches=0` together with a valid successful response as an empty result within the checked scope. If returned count is smaller than the reported total, report truncation. Missing metadata, timeouts, permission errors, unvalidated times and unsupported routes leave coverage unknown. Never change identity, tenant or session to work around access restrictions. Use consistent native `X-Tenant-ID` routing; a payload field is not a substitute for the header.

### Observed native Windows 2.5.53 contract

A disposable, newly initialized free-tier loopback instance of the released Windows
kernel was tested with four synthetic messages in two sessions, using an internal
owner token. Exact hash lookup returned the original message; an incorrect token
returned HTTP 401. Session- and time-filtered lexical search returned the matching
anchor; a keyword-free time window returned the anchor and a differently worded
reply, excluding the other session and the out-of-range record. The time-window
response contained only `count` and `messages`, and returned two records when asked
for `limit=1`. Treat that parameter as a request, not a confirmed server-enforced
cap. The example rejects replies exceeding its requested record budget and
treats missing total/coverage metadata as unknown; this does not limit bytes
already received over the transport. Narrow the explicit interval or use a
separately verified server-side page contract. In dense windows, do not claim
complete retrieval. The small recent fixture does not establish archive
coverage, scoped-agent authorization, other-platform behavior, or the
`/time/around` and `/stream/chrono` contracts. No license seat or production
profile was used.

For a complete walkthrough see [Reconstruct a decision](../RECALL.md). Search, individual lookup and integrity verification are separate operations.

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

[Back to setup](../README.md) · [Release verification](../VERIFICATION.md) · [Support](../SUPPORT.md)

## Contract corrections and release evidence (December 28, 2026)

The November 28 router source snapshot is not a verified match for the current 2.5.54 binary. It compares timestamp strings in time routes; offsets, missing fractions and different fractional widths can change lexical order. The reference client preserves nanosecond precision (up to nine fractional digits), rejects invalid/unknown offsets and checks returned timestamps and exact content/type against lookup. It cannot repair missing rows caused by server-side filtering. Until semantic ordering and coverage are validated on the deployed build, treat native windows as samples, not proof of completeness.

| Operation | Contract / limit |
| --- | --- |
| GET /time/window | from, to, sessionId; snapshot ignores limit and returns recent matching records. Narrow bounds or reject excess results. |
| GET /time/around | timestamp, before, after, sessionId in supplied source; malformed/omitted values and unknown parameters require disposable-build tests. Insertion neighbors are not necessarily chronological. |
| GET /recall | lexical search; full=true selects full index, not a recent search or a complete chronology. |
| GET /lookup | full entryHash, includeMessage=true, authorized session; verify found, type, content, timestamps and masking. |
| GET /stream/chrono | present in source snapshot; do not infer availability or alias /timeline. |
| POST /stats/perf/reset | operator mutation, not GET; verify actual permissions. |

Keep transport and owner/agent authorization separate. Use the local internal token only against a local configured native profile; gateway credentials are separate. A 502 wrapping upstream 403 is an authorization/route diagnostic, not a transient write retry. Preserve a stable logical sourceId and idempotencyKey across uncertain retries, reconcile exact receipts, and investigate 409 rather than resubmitting a known conflict. A read client rejects response bodies over 2 MiB and checks its remaining request budget; socket timeouts are not a hard aggregate deadline against trickle responses.

For integrity failures, stop affected writes, retain the original ledger and evidence, check full verification scope, positions and mismatch details; rebuild-index is only for derived search indexes. Investigate persistent unexpected unconfirmed materialization. A root or prefix match alone is not whole-core verification.

The published REST skill is 3.1.0-mrna; tool discovery and explicit verification are required. Full App local administration commonly uses 18790/18890 and its gateway 18791/18891; legacy helper loopback is 18920 and CTL has its own 18791 default. Use actual configured profile.

## Portable read-only request examples

Use shell variables populated securely for a disposable local configuration. GET uses --get (or -G) with URL encoding.

```sh
curl --fail-with-body --get "$BASE/recall"   -H "X-UMEM-Internal-Token: $LOCAL_TOKEN"   -H "X-Tenant-ID: default"   --data-urlencode 'q=Orchid' --data-urlencode 'sessionId=example-001'   --data-urlencode 'limit=5'
curl --fail-with-body --get "$BASE/lookup"   -H "X-UMEM-Internal-Token: $LOCAL_TOKEN"   -H "X-Tenant-ID: default"   --data-urlencode "entryHash=$FULL_HASH"   --data-urlencode 'includeMessage=true' --data-urlencode 'sessionId=example-001'
```

Generate bounds using the reference client Instant and timedelta functions from the selected exact timestamp, not string slicing or platform-dependent date utilities. Preserve the original timestamp and all nine supported decimal places. Explicitly verify the correct query schema and coverage before using native time routes. Relative repository links point to the product root.
