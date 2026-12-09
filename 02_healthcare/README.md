# Healthcare Knowledge and Patient Support Assistant

Meadow is an independent, local teaching application. Fictional administrative support only. No diagnosis, treatment or medical interpretation. For an emergency contact local emergency services.

## Start here

Open **learning/explorer.html** directly for animated execution, or **learning/guide.html** for the illustrated handbook. Both work offline. The application requires Python 3.12 and package installation on first use. The compiled Next.js portal is included.

On Windows extract the entire folder and double-click **Start-Project.cmd**. Keep the console open. The launcher opens the portal and explorer. Stop with Ctrl+C. For a manual start from this directory use a fresh virtual environment.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn main:app --host 127.0.0.1 --port 8102
```

Open [the portal](http://127.0.0.1:8102/), [API schemas](http://127.0.0.1:8102/docs) or [readiness](http://127.0.0.1:8102/api/health). Readiness should report 50 documents. The accounts **maya** and **arjun** have separate records. **ops** reviews requests. All use the local demonstration password **fieldday123**.

## First exercise

1. Sign in as Maya and ask **Show my appointment schedule**.
2. On a fresh database expect “Fictional visit on 2027-04-16 at 10:30, Cedar desk. Use Requests for scheduling changes.” with a reference and a trace. Inspect the PDF and compare the calculation with Records.
3. Ask “Is my lab report available” and then combine the two questions. Inspect both specialist calls in the trace.
4. In Requests choose **Request appointment**, enter **2027-05-04 Cedar** and confirm. Inspect the pending case.
5. Sign out, enter as ops and approve the demonstration. Inspect Operations. Return to Maya and compare Requests and Records.
6. Use Arjun to verify isolation. Rate an answer and inspect the local aggregate as ops.

Use fictional scheduling information only. For symptoms or medical decisions contact a qualified clinician.

## Specialists and source files

| File | Example | Rule |
|---|---|---|
| agents/appointments.py | Show my appointment schedule | Choose a preferred clinic and time. A coordinator must confirm availability separately. |
| agents/reports.py | Is my lab report available | Only release status is shown. Ask a clinician to explain the report. |
| agents/coverage.py | Check my coverage paperwork | The sample desk checks administrative paperwork. Coverage remains unconfirmed until reviewed. |
| agents/billing.py | Show my billing balance | Compare posted charges with recorded payments and request an itemized copy if needed. |
| agents/referrals.py | Track my referral | The receiving desk records when a referral arrives and assigns a coordinator. |
| agents/records.py | Explain record consent | Request a copy through the review queue and describe the document without personal identifiers. |
| agents/navigation.py | Show clinic location and hours | Visit the welcome desk for directions and accessibility assistance. |

## Review choices

- **Request appointment** requires preferred date and desk.
- **Request report copy** requires fictional report reference.
- **Request care callback** requires preferred callback window.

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
with httpx.Client(base_url="http://127.0.0.1:8102", timeout=60) as client:
    client.post("/api/login", json=dict(name="maya", password="fieldday123")).raise_for_status()
    response = client.post("/api/chat", json={"question": 'Show my appointment schedule'})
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

For development install Node.js 24, enter portal and run npm ci. Set API_PORT to 8102 and run npm run dev with the backend active. Use npm run build to replace portal/out. The same UI source reads domain-specific labels from the gateway. Keep the two services on the same browser origin via the supplied proxy.

Run docker compose up --build from the project root for SQLite. For an isolated PostgreSQL demo use docker compose -f compose.yaml -f compose.postgres.yaml up --build. The Compose credentials are illustrative. Docker, live PostgreSQL and external model or tracking services require separate environment verification.

## Troubleshooting

- If the port is occupied, stop the earlier instance or select another Uvicorn port and use that address.
- If the portal is missing, rebuild portal/out. A blank guide generally means a missing generated file. Run the learning commands in order.
- If an answer uses stale data, distinguish the seeded account from the current runtime database. Restart after regenerating PDFs. Use a fresh FIELD_DATA directory to exercise initial balances.
- If no route matches, use one of the examples and inspect data/domain.json before extending the keyword list.
- If remote metrics are absent, first inspect local Operations. Verify credentials, experiment ID, endpoint reachability and export logs separately.

See **learning/Engineering-Guide.md** for detailed HTTP behavior, database transactions, deployment boundaries, trace investigation and recorded source paths.
