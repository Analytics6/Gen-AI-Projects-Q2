## How a request travels through the application

Follow the opening example in the explorer. The left pane highlights the current architectural component. The right pane shows the packaged source file, function and relevant lines. Use the arrows for individual groups, Play for one chapter and Full tour for the entire sequence. Read aloud depends on browser speech support. Project files lets you inspect complete authored modules. Generated bundles, lockfiles, binary PDFs and large recording datasets are outside that source browser.

### Portal and gateway

The Next.js App Router renders the workspace in portal/app/page.jsx. Its API helper sends same-origin JSON. On initial load the page requests public project configuration and checks for a session. A successful sign-in refreshes the member snapshot. Selecting a specialist fills the composer so that you can edit the question before sending it. A successful chat refreshes persisted history, with the newest answer first. Expand a trace to see the measured operations. Use Library to open a cited page or either learning document.

FastAPI middleware assigns a random request identifier. The login route verifies a salted PBKDF2 digest and issues an opaque, HTTP-only, SameSite cookie. The database stores a hash of the token and an eight-hour expiry. Each protected route resolves the owner from this session. Logging out removes the server-side token. Staff-only operations use a separate dependency. Cookies have project-specific names because browsers share cookies across localhost ports.

### Guardrails and state

Pydantic checks field shapes and size limits. The input filter normalizes Unicode, rejects selected instruction overrides and credential patterns, and masks recognized contact strings. These patterns are incomplete and may reject harmless values. Use invented text throughout. A question that matches no specialist returns a clarification and a false validation flag. The original route list remains available after execution while pending shrinks after each specialist. Facts and source metadata accumulate in order.

The supervisor uses configured keyword matching. Multiple matches run sequentially in configuration order. Each specialist returns control to the conditional routing function. The only normal exit follows the validation node. A recursion limit bounds the graph. Every turn starts with fresh graph state. Conversation history persists for display, and follow-up questions should repeat relevant details.

### Tools and evidence

The MCP client opens a request-local session against a FastMCP server. Its snapshot tool accepts no owner parameter. The captured principal determines which account the internal FastAPI service reads. HTTPX ASGI transport keeps the call in process. Tools read data. Confirmed changes follow the gateway request and review endpoints.

At startup the PDF reader checks each manifest title against extracted page text. Each short page forms one chunk. A normalized 768-dimensional vector hashes words and character trigrams. Chroma stores the vectors in memory. A LangChain retriever filters by specialty, combines cosine similarity with inverse-frequency lexical overlap and title matches, and returns one page. The score is a ranking signal without probability calibration. A restart rebuilds the index. Larger collections would need persisted indexing, chunk overlap, document versioning and measured retrieval thresholds.

The specialist calculates from the current fictional account or supplied inputs. The cited handbook explains the method. Private account facts can change independently of the PDF. The worked examples describe the original Maya fixture. After an approved change, verify values against Records. Output screening checks source identifiers, selected unsafe patterns and length. It cannot prove factual correctness. Optional model ranking changes the order of complete facts only.

## Review transactions

A member selects a request type, supplies the indicated detail and confirms submission. The portal supplies a nonce. Repeating the same owner, nonce and payload returns the existing reference. Reusing that nonce with different content produces HTTP 409. A fresh click generates a fresh nonce, so check the queue before resubmitting after a connection failure.

Submission validates a private copy and saves a pending case. A separate staff account approves or declines it. Approval reads current state under a write lock and reruns the rule. If eligibility has changed, the transaction rolls back. Declining leaves the member snapshot unchanged. The decision and reviewer appear in the request history. Approved actions also appear in the member record. All effects stay inside the training database. No real communications, benefit decisions, payments, permissions or bookings occur.

### Storage model

| Table | Purpose | Useful lookup |
|---|---|---|
| accounts | User, role, salted credential digest and domain JSON | name |
| sessions | Hashed browser token, owner and expiry | token |
| cases | Action index, detail, decision, outcome and retry key | id or owner with nonce |
| conversations | Screened question, answer, references and graph run ID | owner and trace |
| evaluations | Citation coverage, validation flag and latest rating | trace |
| spans | Operation, parent, timing, status and selected metadata | trace |

SQLite uses a dedicated file under runtime. PostgreSQL uses the optional adapter, positional parameter translation and a transaction-scoped advisory lock for serialized writes. The coarse lock is appropriate for small demonstrations. Separate databases are required for separate projects. Set FIELD_DATA to a fresh directory before starting to reset SQLite without losing earlier work. Editing the seed file does not overwrite existing accounts.

## HTTP reference

| Method and route | Access | Result |
|---|---|---|
| GET /api/config | Public | Project labels, example questions and reference index |
| GET /api/health | Public | Database probe and indexed document count |
| POST /api/login | Public | Session cookie |
| POST /api/logout | Session cookie | Revoke the session |
| GET /api/me | Member or staff | Account, recent history and scoped requests |
| POST /api/chat | Member or staff | Answer, routes, evidence and trace |
| POST /api/feedback | Answer owner | Latest helpfulness vote |
| POST /api/requests | Member | Pending case reference or matching retry |
| POST /api/review | Staff | Decision outcome |
| GET /api/ops | Staff | Recent spans, request totals and rating aggregates |
| GET /api/pdf/{ref} | Member or staff | One allowlisted PDF |
| GET /learn/explorer or /learn/guide | Public | Synthetic learning materials including source |

Use /docs for interactive schemas. HTTP 401 indicates missing or expired authentication. HTTP 403 indicates a role or cross-site restriction. HTTP 404 can also conceal another user's answer. HTTP 409 indicates conflicting state or invalid business inputs. HTTP 422 indicates schema or screening failure. An HTTP 200 clarification can still have valid set to false.

## Trace investigation lab

1. Ask the opening question. Copy the trace from the answer.
2. Sign in as ops and open Operations. Locate the same trace in recent spans. Compare the graph span, individual specialist, MCP and retrieval times. Nested durations overlap, so adding every duration double-counts time.
3. Rate the response as the original member. Feedback has its own request trace and references the original answer. Refresh Operations to see aggregate changes.
4. Compare a blocked request with a successful one. A rejection before graph invocation has no specialist span. An export failure can coexist with a successful customer response.
5. Inspect the local database with the queries below. Substitute a synthetic trace using a bound parameter in your SQL client.

```sql
SELECT trace, span, parent, name, ms, status
FROM spans WHERE trace = ? ORDER BY at;

SELECT count(*) AS answers, avg(coverage) AS citation_coverage,
       count(rating) AS rated, avg(rating) AS helpful_share
FROM evaluations;
```

The dashboard shows recent spans and process-independent aggregates from the database. Its request count includes asset and session requests. The initial anonymous session probe can produce an expected 401. Citation coverage measures whether returned source IDs appear in the answer. The validation flag records local checks. Neither metric proves correctness. The latest vote replaces the previous local vote. External exports are best-effort and have no durable retry queue.

## Configuration and operating limits

| Setting | Use |
|---|---|
| FIELD_DATA | SQLite working directory |
| FIELD_POSTGRES | Dedicated PostgreSQL connection string |
| FIELD_HTTPS | Set to 1 only when serving over HTTPS |
| FIELD_LLM, FIELD_MODEL, OPENAI_API_KEY | Set mode to openai for optional multi-fact ordering |
| LANGSMITH_TRACING, LANGSMITH_PROJECT, LANGSMITH_API_KEY | Enable graph traces and feedback export |
| MLFLOW_TRACKING_URI, MLFLOW_EXPERIMENT_ID | Reachable tracking server and existing experiment |
| API_PORT | Next.js development proxy target |

Set environment variables in the launching process. A dotenv loader is not included. Leave external integrations disabled for local exercises. Enabling tracing or external ranking can transmit questions and account details. Never use real confidential data. Before deployment replace shared demo passwords, remove public source materials, enforce robust CSRF and rate limits, introduce managed identities and retention controls, review domain policies and validate integrations in an isolated environment.

## Reading recorded execution

The explorer combines two guided chapters with recorded HTTP requests. Guided steps select representative source regions. Recorded steps group observed application line events by function and file. A line event occurs before execution. The selected state shows the latest captured values in that group. Repeated lines, low-level helpers and third-party internals are omitted. Stacks are thread-local. Database snapshots show counts, decisions and ratings. Durations include recording overhead. No live customer data is loaded by the HTML.

To extend a specialist, update the domain definition, calculation and test expectations. Regenerate PDFs, restart the application with a fresh test directory, rerun tests, record new examples and rebuild both guides. Check changes to source line numbers and example results before sharing the explorer.
