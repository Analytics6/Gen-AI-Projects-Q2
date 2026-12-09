# IT Service Desk Automation Platform

Switch is an independent, local teaching application. Local incident simulation. No device commands, account changes or external notifications.

## Start here

Open **learning/explorer.html** directly for animated execution, or **learning/guide.html** for the illustrated handbook. Both work offline. The application requires Python 3.12 and package installation on first use. The compiled Next.js portal is included.

On Windows extract the entire folder and double-click **Start-Project.cmd**. Keep the console open. The launcher opens the portal and explorer. Stop with Ctrl+C. For a manual start from this directory use a fresh virtual environment.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn main:app --host 127.0.0.1 --port 8108
```

Open [the portal](http://127.0.0.1:8108/), [API schemas](http://127.0.0.1:8108/docs) or [readiness](http://127.0.0.1:8108/api/health). Readiness should report 50 documents. The accounts **maya** and **arjun** have separate records. **ops** reviews requests. All use the local demonstration password **fieldday123**.

## First exercise

1. Sign in as Maya and ask **Calculate incident priority**.
2. On a fresh database expect “INC-51 Investigating. Priority P2 using impact 3 and urgency 2 on scales of 1 to 3.” with a reference and a trace. Inspect the PDF and compare the calculation with Records.
3. Ask “How do I request access” and then combine the two questions. Inspect both specialist calls in the trace.
4. In Requests choose **Open incident**, enter **VPN unavailable** and confirm. Inspect the pending case.
5. Sign out, enter as ops and approve the demonstration. Inspect Operations. Return to Maya and compare Requests and Records.
6. Use Arjun to verify isolation. Rate an answer and inspect the local aggregate as ops.

Use fictional service names. Never paste credentials or live incident details.

## Specialists and source files

| File | Example | Rule |
|---|---|---|
| agents/incidents.py | Calculate incident priority | The local priority matrix combines impact and urgency. A duty manager reviews critical incidents. |
| agents/access.py | How do I request access | Record the requested role and justification. Review never provisions a real account. |
| agents/sla.py | Check remaining SLA minutes | Subtract elapsed service minutes from the fictional target. Negative values indicate overdue work. |
| agents/assets.py | List my assigned assets | Only assigned demonstration equipment is visible. |
| agents/knowledge.py | Help troubleshoot VPN connectivity | Check the approved client status and network availability. Record the displayed error code for the desk. |
| agents/changes.py | Check maintenance overlap | Identify overlapping maintenance windows before scheduling work. |
| agents/problems.py | Find recurring problems | Group related incidents by service and identify the highest count for investigation. |

## Review choices

- **Open incident** requires affected service and symptom.
- **Request access** requires role and business reason.
- **Request incident resolution** requires incident id.

## Architecture and file map

The portal calls the same-origin FastAPI gateway. The gateway resolves identity, screens questions and invokes a LangGraph supervisor. Seven separate specialists read private records through MCP and retrieve supporting PDF pages through LangChain and Chroma. Business rules validate evidence before the response is saved. Confirmed actions follow a separate review transaction. Evaluation and trace records stay local by default.

| Files | Responsibility |
|---|---|
| portal/app, portal/out | Editable Next.js UI and prebuilt export |
| main.py, guardrails.py | Gateway, authentication, input checks and HTTP endpoints |
| graph.py, agents/shared.py | Conditional routing, shared state and evidence assembly |
| mcp_tools.py, domain_api.py | In-process MCP protocol and scoped domain API |
| rag.py, make_pdfs.py | PDF extraction, embeddings, ranking and document generation |
| db.py, postgres.py, business_rules.py | Persistence, optional database adapter and reviewed mutations |
| telemetry.py, evaluation.py | Spans, metrics, feedback and optional remote exports |
| seed.py, scenarios.py | Fixture generation and calculation replay |
| record_lab.py, evaluate.py, build_learning.py | Capture, score and render walkthroughs |
| test_app.py, test_architecture.py, test_workflows.py | HTTP, domain and workflow regression tests |

## API exercise

Run this with the server active. Use only the included synthetic identities.

```python
import httpx
with httpx.Client(base_url="http://127.0.0.1:8108", timeout=60) as client:
    client.post("/api/login", json=dict(name="maya", password="fieldday123")).raise_for_status()
    response = client.post("/api/chat", json={"question": 'Calculate incident priority'})
    response.raise_for_status()
    answer = response.json()
    print(answer["routes"], answer["answer"], answer["sources"], answer["trace"])
    client.post("/api/feedback", json=dict(trace=answer["trace"], helpful=True)).raise_for_status()
    client.post("/api/logout")
```

## Data, tests and reproducibility

The editable domain definition is data/domain.json. The three login fixtures are in data/accounts.json. The manifest maps 50 generated reference pages to source specialists. These are variations of seven teaching topics. The separate data/scenarios.jsonl contains 100 synthetic snapshots and expected calculation outputs. They are replay fixtures, outside the live account database. Their expected values come from the same implementation and help detect changes. The explicit reference calculation test provides an additional independent check.

Activate the virtual environment and run the following commands from the project root. Regeneration replaces generated teaching files. Keep custom editions separately.

```shell
python -m pip install -r requirements-learning.txt
python seed.py
python make_pdfs.py
python scenarios.py --generate
python scenarios.py
python record_lab.py
python evaluate.py
python build_learning.py
python -m pytest -q
```

The recorder uses disposable SQLite data and disables remote tracking. Evaluation reads the latest recordings and checks seven canonical questions for route inclusion, reference category, expected text and local validation. This small regression set does not measure general accuracy. Add paraphrases, ambiguous inputs and independent human judgments before using results for model selection.

## Frontend and containers

For development install Node.js 24, enter portal and run npm ci. Set API_PORT to 8108 and run npm run dev with the backend active. Use npm run build to replace portal/out. The same UI source reads domain-specific labels from the gateway. Keep the two services on the same browser origin via the supplied proxy.

Run docker compose up --build from the project root for SQLite. For an isolated PostgreSQL demo use docker compose -f compose.yaml -f compose.postgres.yaml up --build. The Compose credentials are illustrative. Docker, live PostgreSQL and external model or tracking services require separate environment verification.

## Troubleshooting

- If the port is occupied, stop the earlier instance or select another Uvicorn port and use that address.
- If the portal is missing, rebuild portal/out. A blank guide generally means a missing generated file. Run the learning commands in order.
- If an answer uses stale data, distinguish the seeded account from the current runtime database. Restart after regenerating PDFs. Use a fresh FIELD_DATA directory to exercise initial balances.
- If no route matches, use one of the examples and inspect data/domain.json before extending the keyword list.
- If remote metrics are absent, first inspect local Operations. Verify credentials, experiment ID, endpoint reachability and export logs separately.

See **learning/Engineering-Guide.md** for detailed HTTP behavior, database transactions, deployment boundaries, trace investigation and recorded source paths.


![Architecture](architecture.svg)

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


## Seven worked requests

### Incident triage

The local priority matrix combines impact and urgency. A duty manager reviews critical incidents.

Open `agents/incidents.py` and compare the calculation with this recorded response.

```json
{
  "question": "Calculate incident priority",
  "trace": "44cbf489722d2e2b82bbe9550c09fb5c",
  "routes": [
    "incidents"
  ],
  "sources": [
    {
      "id": "D002",
      "title": "Incident triage / Worked example",
      "page": 1,
      "score": 7.786
    }
  ],
  "answer": "INC-51 Investigating. Priority P2 using impact 3 and urgency 2 on scales of 1 to 3. [D002]\n\nLocal incident simulation. No device commands, account changes or external notifications.",
  "valid": true,
  "mode": "local"
}
```

The recorded call sequence includes the following application frames. Repeated entries show control returning to a function.

- `main.py` · observe · lines 33, 34, 35, 36, 38, 39, 42
- `main.py` · user · lines 59, 60, 61, 62, 63, 64, 66, 68
- `main.py` · chat · lines 178, 179
- `guardrails.py` · clean · lines 19, 20, 22, 26, 31
- `main.py` · chat · lines 178, 180, 181, 182, 193, 194, 195, 196, 197
- `graph.py` · supervisor · lines 22, 23, 26, 24, 27, 29, 25, 32, 33
- `graph.py` · next_node · lines 37
- `agents/incidents.py` · run · lines 9
- `agents/shared.py` · answer · lines 25, 26
- `mcp_tools.py` · call · lines 33, 34
- `mcp_tools.py` · server · lines 12
- `domain_api.py` · domain_api · lines 9, 11, 12, 20
- `mcp_tools.py` · server · lines 14, 22, 24, 25, 29
- `mcp_tools.py` · call · lines 35
- `mcp_tools.py` · snapshot · lines 27
- `mcp_tools.py` · get · lines 15, 16, 17, 18
- `domain_api.py` · snapshot · lines 13, 14, 15, 16, 17
- `mcp_tools.py` · get · lines 19, 20, 15
- `mcp_tools.py` · call · lines 36, 38, 34, 33
- `agents/shared.py` · answer · lines 27, 28
- `rag.py` · _get_relevant_documents · lines 84, 85, 86, 87, 88, 89, 91, 92, 93, 95, 107, 115, 108, 109, 110, 111, 112
- `agents/shared.py` · answer · lines 27, 29, 30
- `agents/incidents.py` · calculate · lines 5
- `agents/shared.py` · answer · lines 33, 34, 35, 36, 25
- `graph.py` · next_node · lines 37
- `business_rules.py` · finish · lines 11, 12, 19, 20
- `guardrails.py` · validate · lines 35, 36, 39, 41, 43
- `business_rules.py` · finish · lines 29, 30, 57, 11
- `main.py` · chat · lines 193, 200, 201, 202, 203, 205
- `evaluation.py` · measure · lines 13, 14, 15, 16, 17, 18, 19, 20
- `main.py` · chat · lines 206, 207, 208, 209, 211, 212, 213, 215, 216
- `main.py` · observe · lines 43, 44, 45, 46, 47, 49, 36, 51
- `evaluation.py` · export · lines 63, 69

### Access requests

Record the requested role and justification. Review never provisions a real account.

Open `agents/access.py` and compare the calculation with this recorded response.

```json
{
  "question": "How do I request access",
  "trace": "6a0b08f16dc41d7346382e113b375e04",
  "routes": [
    "access"
  ],
  "sources": [
    {
      "id": "D012",
      "title": "Access requests / Review procedure",
      "page": 1,
      "score": 10.647
    }
  ],
  "answer": "Submit a role and business justification. Approval only records a simulated decision. [D012]\n\nLocal incident simulation. No device commands, account changes or external notifications.",
  "valid": true,
  "mode": "local"
}
```

The recorded call sequence includes the following application frames. Repeated entries show control returning to a function.

- `main.py` · observe · lines 33, 34, 35, 36, 38, 39, 42
- `main.py` · user · lines 59, 60, 61, 62, 63, 64, 66, 68
- `main.py` · chat · lines 178, 179
- `guardrails.py` · clean · lines 19, 20, 22, 26, 31
- `main.py` · chat · lines 178, 180, 181, 182, 193, 194, 195, 196, 197
- `graph.py` · supervisor · lines 22, 23, 26, 24, 27, 29, 25, 32, 33
- `graph.py` · next_node · lines 37
- `agents/access.py` · run · lines 9
- `agents/shared.py` · answer · lines 25, 26
- `mcp_tools.py` · call · lines 33, 34
- `mcp_tools.py` · server · lines 12
- `domain_api.py` · domain_api · lines 9, 11, 12, 20
- `mcp_tools.py` · server · lines 14, 22, 24, 25, 29
- `mcp_tools.py` · call · lines 35
- `mcp_tools.py` · snapshot · lines 27
- `mcp_tools.py` · get · lines 15, 16, 17, 18
- `domain_api.py` · snapshot · lines 13, 14, 15, 16, 17
- `mcp_tools.py` · get · lines 19, 20, 15
- `mcp_tools.py` · call · lines 36, 38, 34, 33
- `agents/shared.py` · answer · lines 27, 28
- `rag.py` · _get_relevant_documents · lines 84, 85, 86, 87, 88, 89, 91, 92, 93, 95, 107, 115, 108, 109, 110, 111, 112
- `agents/shared.py` · answer · lines 27, 29, 30
- `agents/access.py` · calculate · lines 5
- `agents/shared.py` · answer · lines 33, 34, 35, 36, 25
- `graph.py` · next_node · lines 37
- `business_rules.py` · finish · lines 11, 12, 19, 20
- `guardrails.py` · validate · lines 35, 36, 39, 41, 43
- `business_rules.py` · finish · lines 29, 30, 57, 11
- `main.py` · chat · lines 193, 200, 201, 202, 203, 205
- `evaluation.py` · measure · lines 13, 14, 15, 16, 17, 18, 19, 20
- `main.py` · chat · lines 206, 207, 208, 209, 211, 212, 213, 215, 216
- `main.py` · observe · lines 43, 44, 45, 46, 47, 49, 36, 51
- `evaluation.py` · export · lines 63, 69

### SLA monitoring

Subtract elapsed service minutes from the fictional target. Negative values indicate overdue work.

Open `agents/sla.py` and compare the calculation with this recorded response.

```json
{
  "question": "Check remaining SLA minutes",
  "trace": "57b4de845955c3730b9273c67d9a7f30",
  "routes": [
    "sla"
  ],
  "sources": [
    {
      "id": "D017",
      "title": "SLA monitoring / Worked example",
      "page": 1,
      "score": 8.661
    }
  ],
  "answer": "Signed SLA minutes remaining 45. Negative means overdue. [D017]\n\nLocal incident simulation. No device commands, account changes or external notifications.",
  "valid": true,
  "mode": "local"
}
```

The recorded call sequence includes the following application frames. Repeated entries show control returning to a function.

- `main.py` · observe · lines 33, 34, 35, 36, 38, 39, 42
- `main.py` · user · lines 59, 60, 61, 62, 63, 64, 66, 68
- `main.py` · chat · lines 178, 179
- `guardrails.py` · clean · lines 19, 20, 22, 26, 31
- `main.py` · chat · lines 178, 180, 181, 182, 193, 194, 195, 196, 197
- `graph.py` · supervisor · lines 22, 23, 26, 24, 27, 29, 25, 32, 33
- `graph.py` · next_node · lines 37
- `agents/sla.py` · run · lines 9
- `agents/shared.py` · answer · lines 25, 26
- `mcp_tools.py` · call · lines 33, 34
- `mcp_tools.py` · server · lines 12
- `domain_api.py` · domain_api · lines 9, 11, 12, 20
- `mcp_tools.py` · server · lines 14, 22, 24, 25, 29
- `mcp_tools.py` · call · lines 35
- `mcp_tools.py` · snapshot · lines 27
- `mcp_tools.py` · get · lines 15, 16, 17, 18
- `domain_api.py` · snapshot · lines 13, 14, 15, 16, 17
- `mcp_tools.py` · get · lines 19, 20, 15
- `mcp_tools.py` · call · lines 36, 38, 34, 33
- `agents/shared.py` · answer · lines 27, 28
- `rag.py` · _get_relevant_documents · lines 84, 85, 86, 87, 88, 89, 91, 92, 93, 95, 107, 115, 108, 109, 110, 111, 112
- `agents/shared.py` · answer · lines 27, 29, 30
- `agents/sla.py` · calculate · lines 5
- `agents/shared.py` · answer · lines 33, 34, 35, 36, 25
- `graph.py` · next_node · lines 37
- `business_rules.py` · finish · lines 11, 12, 19, 20
- `guardrails.py` · validate · lines 35, 36, 39, 41, 43
- `business_rules.py` · finish · lines 29, 30, 57, 11
- `main.py` · chat · lines 193, 200, 201, 202, 203, 205
- `evaluation.py` · measure · lines 13, 14, 15, 16, 17, 18, 19, 20
- `main.py` · chat · lines 206, 207, 208, 209, 211, 212, 213, 215, 216
- `main.py` · observe · lines 43, 44, 45, 46, 47, 49, 36, 51
- `evaluation.py` · export · lines 63, 69

### Asset register

Only assigned demonstration equipment is visible.

Open `agents/assets.py` and compare the calculation with this recorded response.

```json
{
  "question": "List my assigned assets",
  "trace": "bdb676e9466f5ea85252ab97b0bcfa79",
  "routes": [
    "assets"
  ],
  "sources": [
    {
      "id": "D024",
      "title": "Asset register / Worked example",
      "page": 1,
      "score": 7.682
    }
  ],
  "answer": "Assigned: LT-81, Dock-22. [D024]\n\nLocal incident simulation. No device commands, account changes or external notifications.",
  "valid": true,
  "mode": "local"
}
```

The recorded call sequence includes the following application frames. Repeated entries show control returning to a function.

- `main.py` · observe · lines 33, 34, 35, 36, 38, 39, 42
- `main.py` · user · lines 59, 60, 61, 62, 63, 64, 66, 68
- `main.py` · chat · lines 178, 179
- `guardrails.py` · clean · lines 19, 20, 22, 26, 31
- `main.py` · chat · lines 178, 180, 181, 182, 193, 194, 195, 196, 197
- `graph.py` · supervisor · lines 22, 23, 26, 24, 27, 29, 25, 32, 33
- `graph.py` · next_node · lines 37
- `agents/assets.py` · run · lines 9
- `agents/shared.py` · answer · lines 25, 26
- `mcp_tools.py` · call · lines 33, 34
- `mcp_tools.py` · server · lines 12
- `domain_api.py` · domain_api · lines 9, 11, 12, 20
- `mcp_tools.py` · server · lines 14, 22, 24, 25, 29
- `mcp_tools.py` · call · lines 35
- `mcp_tools.py` · snapshot · lines 27
- `mcp_tools.py` · get · lines 15, 16, 17, 18
- `domain_api.py` · snapshot · lines 13, 14, 15, 16, 17
- `mcp_tools.py` · get · lines 19, 20, 15
- `mcp_tools.py` · call · lines 36, 38, 34, 33
- `agents/shared.py` · answer · lines 27, 28
- `rag.py` · _get_relevant_documents · lines 84, 85, 86, 87, 88, 89, 91, 92, 93, 95, 107, 115, 108, 109, 110, 111, 112
- `agents/shared.py` · answer · lines 27, 29, 30
- `agents/assets.py` · calculate · lines 5
- `agents/shared.py` · answer · lines 33, 34, 35, 36, 25
- `graph.py` · next_node · lines 37
- `business_rules.py` · finish · lines 11, 12, 19, 20
- `guardrails.py` · validate · lines 35, 36, 39, 41, 43
- `business_rules.py` · finish · lines 29, 30, 57, 11
- `main.py` · chat · lines 193, 200, 201, 202, 203, 205
- `evaluation.py` · measure · lines 13, 14, 15, 16, 17, 18, 19, 20
- `main.py` · chat · lines 206, 207, 208, 209, 211, 212, 213, 215, 216
- `main.py` · observe · lines 43, 44, 45, 46, 47, 49, 36, 51
- `evaluation.py` · export · lines 63, 69

### Knowledge desk

Check the approved client status and network availability. Record the displayed error code for the desk.

Open `agents/knowledge.py` and compare the calculation with this recorded response.

```json
{
  "question": "Help troubleshoot VPN connectivity",
  "trace": "b957930f0ca639c9b6ef5382b812db52",
  "routes": [
    "knowledge",
    "problems"
  ],
  "sources": [
    {
      "id": "D031",
      "title": "Knowledge desk / Worked example",
      "page": 1,
      "score": 4.542
    },
    {
      "id": "D045",
      "title": "Recurring problems / Worked example",
      "page": 1,
      "score": 2.594
    }
  ],
  "answer": "Record the client status and error code. If connectivity is still affected, open an incident. [D031]\n\nMost frequent service: VPN 7 incidents. [D045]\n\nLocal incident simulation. No device commands, account changes or external notifications.",
  "valid": true,
  "mode": "local"
}
```

The recorded call sequence includes the following application frames. Repeated entries show control returning to a function.

- `main.py` · observe · lines 33, 34, 35, 36, 38, 39, 42
- `main.py` · user · lines 59, 60, 61, 62, 63, 64, 66, 68
- `main.py` · chat · lines 178, 179
- `guardrails.py` · clean · lines 19, 20, 22, 26, 31
- `main.py` · chat · lines 178, 180, 181, 182, 193, 194, 195, 196, 197
- `graph.py` · supervisor · lines 22, 23, 26, 24, 27, 29, 25, 32, 33
- `graph.py` · next_node · lines 37
- `agents/knowledge.py` · run · lines 9
- `agents/shared.py` · answer · lines 25, 26
- `mcp_tools.py` · call · lines 33, 34
- `mcp_tools.py` · server · lines 12
- `domain_api.py` · domain_api · lines 9, 11, 12, 20
- `mcp_tools.py` · server · lines 14, 22, 24, 25, 29
- `mcp_tools.py` · call · lines 35
- `mcp_tools.py` · snapshot · lines 27
- `mcp_tools.py` · get · lines 15, 16, 17, 18
- `domain_api.py` · snapshot · lines 13, 14, 15, 16, 17
- `mcp_tools.py` · get · lines 19, 20, 15
- `mcp_tools.py` · call · lines 36, 38, 34, 33
- `agents/shared.py` · answer · lines 27, 28
- `rag.py` · _get_relevant_documents · lines 84, 85, 86, 87, 88, 89, 91, 92, 93, 95, 107, 115, 108, 109, 110, 111, 112
- `agents/shared.py` · answer · lines 27, 29, 30
- `agents/knowledge.py` · calculate · lines 5
- `agents/shared.py` · answer · lines 33, 34, 35, 36, 25
- `graph.py` · next_node · lines 37
- `agents/problems.py` · run · lines 15
- `agents/shared.py` · answer · lines 25, 26
- `mcp_tools.py` · call · lines 33, 34
- `mcp_tools.py` · server · lines 12
- `domain_api.py` · domain_api · lines 9, 11, 12, 20
- `mcp_tools.py` · server · lines 14, 22, 24, 25, 29
- `mcp_tools.py` · call · lines 35
- `mcp_tools.py` · snapshot · lines 27
- `mcp_tools.py` · get · lines 15, 16, 17, 18
- `domain_api.py` · snapshot · lines 13, 14, 15, 16, 17
- `mcp_tools.py` · get · lines 19, 20, 15
- `mcp_tools.py` · call · lines 36, 38, 34, 33
- `agents/shared.py` · answer · lines 27, 28
- `rag.py` · _get_relevant_documents · lines 84, 85, 86, 87, 88, 89, 91, 92, 93, 95, 107, 115, 108, 109, 110, 111, 112
- `agents/shared.py` · answer · lines 27, 29, 30
- `agents/problems.py` · calculate · lines 6, 7, 8, 9, 10, 5
- `agents/shared.py` · answer · lines 33, 34, 35, 36, 25
- `graph.py` · next_node · lines 37
- `business_rules.py` · finish · lines 11, 12, 19, 20
- `guardrails.py` · validate · lines 35, 36, 39, 41, 43
- `business_rules.py` · finish · lines 29, 30, 57, 11
- `main.py` · chat · lines 193, 200, 201, 202, 203, 205
- `evaluation.py` · measure · lines 13, 14, 15, 16, 17, 18, 19, 20
- `main.py` · chat · lines 206, 207, 208, 209, 211, 212, 213, 215, 216
- `main.py` · observe · lines 43, 44, 45, 46, 47, 49, 36, 51
- `evaluation.py` · export · lines 63, 69

### Change calendar

Identify overlapping maintenance windows before scheduling work.

Open `agents/changes.py` and compare the calculation with this recorded response.

```json
{
  "question": "Check maintenance overlap",
  "trace": "59bacdf8397cdda2c9b984c0904d16e2",
  "routes": [
    "changes"
  ],
  "sources": [
    {
      "id": "D038",
      "title": "Change calendar / Worked example",
      "page": 1,
      "score": 3.559
    }
  ],
  "answer": "Overlapping hour windows: [([10, 13], [12, 14])] [D038]\n\nLocal incident simulation. No device commands, account changes or external notifications.",
  "valid": true,
  "mode": "local"
}
```

The recorded call sequence includes the following application frames. Repeated entries show control returning to a function.

- `main.py` · observe · lines 33, 34, 35, 36, 38, 39, 42
- `main.py` · user · lines 59, 60, 61, 62, 63, 64, 66, 68
- `main.py` · chat · lines 178, 179
- `guardrails.py` · clean · lines 19, 20, 22, 26, 31
- `main.py` · chat · lines 178, 180, 181, 182, 193, 194, 195, 196, 197
- `graph.py` · supervisor · lines 22, 23, 26, 24, 27, 29, 25, 32, 33
- `graph.py` · next_node · lines 37
- `agents/changes.py` · run · lines 16
- `agents/shared.py` · answer · lines 25, 26
- `mcp_tools.py` · call · lines 33, 34
- `mcp_tools.py` · server · lines 12
- `domain_api.py` · domain_api · lines 9, 11, 12, 20
- `mcp_tools.py` · server · lines 14, 22, 24, 25, 29
- `mcp_tools.py` · call · lines 35
- `mcp_tools.py` · snapshot · lines 27
- `mcp_tools.py` · get · lines 15, 16, 17, 18
- `domain_api.py` · snapshot · lines 13, 14, 15, 16, 17
- `mcp_tools.py` · get · lines 19, 20, 15
- `mcp_tools.py` · call · lines 36, 38, 34, 33
- `agents/shared.py` · answer · lines 27, 28
- `rag.py` · _get_relevant_documents · lines 84, 85, 86, 87, 88, 89, 91, 92, 93, 95, 107, 115, 108, 109, 110, 111, 112
- `agents/shared.py` · answer · lines 27, 29, 30
- `agents/changes.py` · calculate · lines 5, 8, 6, 9, 10, 7
- `agents/shared.py` · answer · lines 33, 34, 35, 36, 25
- `graph.py` · next_node · lines 37
- `business_rules.py` · finish · lines 11, 12, 19, 20
- `guardrails.py` · validate · lines 35, 36, 39, 41, 43
- `business_rules.py` · finish · lines 29, 30, 57, 11
- `main.py` · chat · lines 193, 200, 201, 202, 203, 205
- `evaluation.py` · measure · lines 13, 14, 15, 16, 17, 18, 19, 20
- `main.py` · chat · lines 206, 207, 208, 209, 211, 212, 213, 215, 216
- `main.py` · observe · lines 43, 44, 45, 46, 47, 49, 36, 51
- `evaluation.py` · export · lines 63, 69

### Recurring problems

Group related incidents by service and identify the highest count for investigation.

Open `agents/problems.py` and compare the calculation with this recorded response.

```json
{
  "question": "Find recurring problems",
  "trace": "bb279cbcefbb0d1626b8a0376b7a5672",
  "routes": [
    "problems"
  ],
  "sources": [
    {
      "id": "D045",
      "title": "Recurring problems / Worked example",
      "page": 1,
      "score": 11.571
    }
  ],
  "answer": "Most frequent service: VPN 7 incidents. [D045]\n\nLocal incident simulation. No device commands, account changes or external notifications.",
  "valid": true,
  "mode": "local"
}
```

The recorded call sequence includes the following application frames. Repeated entries show control returning to a function.

- `main.py` · observe · lines 33, 34, 35, 36, 38, 39, 42
- `main.py` · user · lines 59, 60, 61, 62, 63, 64, 66, 68
- `main.py` · chat · lines 178, 179
- `guardrails.py` · clean · lines 19, 20, 22, 26, 31
- `main.py` · chat · lines 178, 180, 181, 182, 193, 194, 195, 196, 197
- `graph.py` · supervisor · lines 22, 23, 26, 24, 27, 29, 25, 32, 33
- `graph.py` · next_node · lines 37
- `agents/problems.py` · run · lines 15
- `agents/shared.py` · answer · lines 25, 26
- `mcp_tools.py` · call · lines 33, 34
- `mcp_tools.py` · server · lines 12
- `domain_api.py` · domain_api · lines 9, 11, 12, 20
- `mcp_tools.py` · server · lines 14, 22, 24, 25, 29
- `mcp_tools.py` · call · lines 35
- `mcp_tools.py` · snapshot · lines 27
- `mcp_tools.py` · get · lines 15, 16, 17, 18
- `domain_api.py` · snapshot · lines 13, 14, 15, 16, 17
- `mcp_tools.py` · get · lines 19, 20, 15
- `mcp_tools.py` · call · lines 36, 38, 34, 33
- `agents/shared.py` · answer · lines 27, 28
- `rag.py` · _get_relevant_documents · lines 84, 85, 86, 87, 88, 89, 91, 92, 93, 95, 107, 115, 108, 109, 110, 111, 112
- `agents/shared.py` · answer · lines 27, 29, 30
- `agents/problems.py` · calculate · lines 6, 7, 8, 9, 10, 5
- `agents/shared.py` · answer · lines 33, 34, 35, 36, 25
- `graph.py` · next_node · lines 37
- `business_rules.py` · finish · lines 11, 12, 19, 20
- `guardrails.py` · validate · lines 35, 36, 39, 41, 43
- `business_rules.py` · finish · lines 29, 30, 57, 11
- `main.py` · chat · lines 193, 200, 201, 202, 203, 205
- `evaluation.py` · measure · lines 13, 14, 15, 16, 17, 18, 19, 20
- `main.py` · chat · lines 206, 207, 208, 209, 211, 212, 213, 215, 216
- `main.py` · observe · lines 43, 44, 45, 46, 47, 49, 36, 51
- `evaluation.py` · export · lines 63, 69

## Recorded request catalogue

|Scenario|Endpoint|HTTP|Observed groups|
|---|---|---:|---:|
|Sign in as maya|/api/login|200|3|
|Incident triage|/api/chat|200|33|
|Access requests|/api/chat|200|33|
|SLA monitoring|/api/chat|200|33|
|Asset register|/api/chat|200|33|
|Knowledge desk|/api/chat|200|51|
|Change calendar|/api/chat|200|33|
|Recurring problems|/api/chat|200|33|
|Two specialists in one request|/api/chat|200|51|
|Rate the answer|/api/feedback|200|5|
|Mask a contact address|/api/chat|200|33|
|Ask for clarification|/api/chat|200|13|
|Block an instruction override|/api/chat|422|6|
|Open incident|/api/requests|200|11|
|Replay the same request|/api/requests|200|6|
|Reject a member review|/api/review|403|4|
|End the member session|/api/logout|200|3|
|Sign in as ops|/api/login|200|3|
|Approve the pending request|/api/review|200|12|
|Prevent repeated approval|/api/review|409|6|

## Evaluation results


```json
{
  "scores": {
    "route_hit": 1.0,
    "reference_hit": 1.0,
    "expected_text": 1.0,
    "validated": 1.0
  },
  "cases": [
    {
      "question": "Calculate incident priority",
      "routes": [
        "incidents"
      ],
      "route_hit": true,
      "reference_hit": true,
      "expected_text": true,
      "validated": true
    },
    {
      "question": "How do I request access",
      "routes": [
        "access"
      ],
      "route_hit": true,
      "reference_hit": true,
      "expected_text": true,
      "validated": true
    },
    {
      "question": "Check remaining SLA minutes",
      "routes": [
        "sla"
      ],
      "route_hit": true,
      "reference_hit": true,
      "expected_text": true,
      "validated": true
    },
    {
      "question": "List my assigned assets",
      "routes": [
        "assets"
      ],
      "route_hit": true,
      "reference_hit": true,
      "expected_text": true,
      "validated": true
    },
    {
      "question": "Help troubleshoot VPN connectivity",
      "routes": [
        "knowledge",
        "problems"
      ],
      "route_hit": true,
      "reference_hit": true,
      "expected_text": true,
      "validated": true
    },
    {
      "question": "Check maintenance overlap",
      "routes": [
        "changes"
      ],
      "route_hit": true,
      "reference_hit": true,
      "expected_text": true,
      "validated": true
    },
    {
      "question": "Find recurring problems",
      "routes": [
        "problems"
      ],
      "route_hit": true,
      "reference_hit": true,
      "expected_text": true,
      "validated": true
    }
  ]
}
```


## Source index

- `.dockerignore` · 11 lines
- `.gitignore` · 10 lines
- `Dockerfile` · 21 lines
- `README.md` · 115 lines
- `Start-Project.cmd` · 28 lines
- `agents/__init__.py` · 1 lines
- `agents/access.py` · 9 lines
- `agents/assets.py` · 9 lines
- `agents/changes.py` · 16 lines
- `agents/incidents.py` · 9 lines
- `agents/knowledge.py` · 9 lines
- `agents/problems.py` · 15 lines
- `agents/shared.py` · 37 lines
- `agents/sla.py` · 9 lines
- `build_learning.py` · 291 lines
- `business_rules.py` · 132 lines
- `compose.postgres.yaml` · 22 lines
- `compose.yaml` · 18 lines
- `data/accounts.json` · 98 lines
- `data/domain.json` · 110 lines
- `data/knowledge.json` · 352 lines
- `data/manifest.json` · 252 lines
- `db.py` · 66 lines
- `domain_api.py` · 20 lines
- `evaluate.py` · 41 lines
- `evaluation.py` · 88 lines
- `graph.py` · 56 lines
- `guardrails.py` · 43 lines
- `launch.py` · 28 lines
- `learning/benchmark.json` · 81 lines
- `learning/guide.css` · 1 lines
- `learning/handbook.md` · 100 lines
- `learning/view.html` · 95 lines
- `main.py` · 268 lines
- `make_pdfs.py` · 43 lines
- `mcp_tools.py` · 38 lines
- `portal/app/api.js` · 17 lines
- `portal/app/layout.jsx` · 6 lines
- `portal/app/page.jsx` · 100 lines
- `portal/app/style.css` · 35 lines
- `portal/next.config.mjs` · 6 lines
- `portal/package.json` · 13 lines
- `postgres.py` · 48 lines
- `rag.py` · 116 lines
- `record_lab.py` · 186 lines
- `requirements-learning.txt` · 2 lines
- `requirements.txt` · 15 lines
- `scenarios.py` · 53 lines
- `seed.py` · 93 lines
- `telemetry.py` · 62 lines
- `test_app.py` · 129 lines
- `test_architecture.py` · 25 lines
- `test_workflows.py` · 26 lines
