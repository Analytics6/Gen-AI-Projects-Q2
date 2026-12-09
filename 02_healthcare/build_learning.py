"""Build the offline explorer and both editions of the handbook from local source."""

import json, html, markdown
from seed import C, ROOT

L = ROOT / "learning"


def read(p):
    return p.read_text(encoding="utf8")


def save(p, s):
    p.write_text(s, encoding="utf8")


def load(p):
    return json.loads(read(p))


def block(v):
    return "\n\n```json\n" + json.dumps(v, indent=2, ensure_ascii=False) + "\n```\n\n"


agents = C["agents"]
records = load(L / "recordings.json")
files = {}
for pattern in [
    "*.py",
    "agents/*.py",
    "portal/app/*",
    "portal/package.json",
    "portal/next.config.mjs",
    "data/*.json",
    "*.yaml",
    "*.cmd",
    "*.txt",
    "Dockerfile",
    ".gitignore",
    ".dockerignore",
    "README.md",
    "learning/view.html",
    "learning/guide.css",
    "learning/benchmark.json",
    "learning/handbook.md",
]:
    for f in ROOT.glob(pattern):
        files[f.relative_to(ROOT).as_posix()] = read(f)
desc = dict(
    portal="The Next.js client sends same-origin JSON, renders citations and displays saved history.",
    gateway="FastAPI validates the request schema, resolves the session and assigns a trace ID.",
    guard="Normalize text, screen selected unsafe patterns and mask recognized contacts before storing a question.",
    supervisor="Match every configured intent, preserve the ordered route list and consume a separate pending queue.",
    mcp="A request-scoped MCP session calls an internal FastAPI endpoint bound to the authenticated owner.",
    rag="Rank PDF pages within the selected specialty using Chroma cosine distance and lexical overlap.",
    db="Read the authorized account snapshot or persist a transaction using parameterized SQL.",
    rules="Check evidence, action eligibility and role boundaries. Recheck mutable state inside the review transaction.",
    final="Return verified facts and citations. Store evaluation results and accept owner-scoped feedback.",
)
desc.update({"agent_" + a["id"]: a["rule"] for a in agents})
notes = dict(
    observe="Start or finish the HTTP span, attach the trace header and classify the response status.",
    user="Hash the session cookie and check its expiry against server-side state.",
    login="Verify the salted credential digest and issue an expiring random session.",
    chat="Coordinate input screening, graph execution and persistence. The highlighted lines show which phase is active.",
    supervisor=desc["supervisor"],
    next_node="Select the first pending specialist. An empty queue transfers control to validation.",
    answer="Fetch the scoped snapshot and reference page, compute a fact and remove one pending route.",
    server="Build the MCP tool registry for this owner. The tool has no owner argument.",
    call="Open the in-memory protocol session, invoke the registered tool and decode its JSON response.",
    snapshot="Retrieve the record through the owner-bound service.",
    get="Send the internal request through ASGI transport. No network hop is required.",
    finish="Validate evidence and optionally reorder complete facts. Fall back to the local order if ranking fails.",
    measure="Measure citation presence, validation status, route count and fallback usage.",
    export="Send optional tracking metrics when configured. The local record survives an export failure.",
    submit="Check the nonce and validate a private copy before inserting a pending request.",
    decide="Require a pending case, apply the selected decision once and commit the result with the updated account.",
    domain_change="Apply the domain rule to a copy during submission or to the locked account during approval.",
    staff="Require a staff session before reading operations or reviewing a request.",
    feedback="Verify answer ownership before saving the latest helpfulness rating.",
    validate="Reject unknown references, oversized facts and detected unsafe output.",
)


def node(s, last):
    f = s["f"]
    fn = s["fn"]
    if f == "agents/shared.py":
        return last
    if f.startswith("agents/"):
        return "agent_" + f[7:-3]
    if fn in ["validate", "review", "request_action"]:
        return "rules"
    if fn == "feedback":
        return "final"
    if fn == "chat" and "result" in s.get("state", {}):
        return "final"
    return {
        "graph.py": "supervisor",
        "mcp_tools.py": "mcp",
        "domain_api.py": "db",
        "db.py": "db",
        "business_rules.py": "rules",
        "evaluation.py": "final",
        "guardrails.py": "guard",
        "rag.py": "rag",
        "telemetry.py": "final",
    }.get(f, "gateway")


def guided(n, f, anchor, title, value=""):
    lines = files[f].splitlines()
    i = next(j for j, x in enumerate(lines, 1) if anchor in x)
    return dict(
        node=n,
        f=f,
        fn=anchor,
        lines=list(range(i, min(i + 8, len(lines) + 1))),
        title=title,
        why=desc[n],
        value=value,
    )


first = agents[0]
k = first["id"]
steps = [
    guided(
        "portal",
        "portal/app/page.jsx",
        "Ask a question",
        "Enter the sample question",
        first["example"],
    ),
    guided("portal", "portal/app/api.js", "fetch(", "Send JSON"),
    guided("gateway", "main.py", "def user(", "Resolve identity"),
    guided("guard", "guardrails.py", "def clean(", "Screen the question"),
    guided("supervisor", "graph.py", "def supervisor(", "Classify intent"),
    guided("agent_" + k, "agents/" + k + ".py", "def run(", "Enter the specialist"),
    guided("mcp", "mcp_tools.py", "def call(", "Invoke the account tool"),
    guided("db", "domain_api.py", "def snapshot(", "Load private data"),
    guided("rag", "rag.py", "def _get_relevant_documents", "Find the reference page"),
    guided(
        "agent_" + k,
        "agents/" + k + ".py",
        "def calculate(",
        "Compute the result",
        first["expected"],
    ),
    guided("rules", "business_rules.py", "def finish(", "Validate the answer"),
    guided("final", "evaluation.py", "def measure(", "Measure citation coverage"),
    guided(
        "portal",
        "portal/app/page.jsx",
        "Helpful?",
        "Render the response and offer feedback",
    ),
]
chapters = [
    dict(
        name="Complete request and response",
        q=first["example"],
        why="Guided overview. Select the recorded specialist chapter for measured calls.",
        steps=steps,
    ),
    dict(
        name="Build the PDF index",
        q="How does the knowledge base load?",
        why="Offline preparation and application startup.",
        steps=[
            guided("db", "seed.py", "def generate(", "Generate the fixtures"),
            guided("rag", "make_pdfs.py", "def build(", "Write the PDFs"),
            guided("gateway", "main.py", "def lifespan(", "Start FastAPI"),
            guided(
                "rag", "rag.py", "def load_pages(", "Read the manifest and extract text"
            ),
            guided(
                "rag", "rag.py", "def vector(", "Encode terms and character fragments"
            ),
            guided("rag", "rag.py", "def index(", "Populate Chroma"),
        ],
    ),
]
for r in records:
    ss = []
    last = "gateway"
    for s in r.pop("steps"):
        n = node(s, last)
        if n.startswith("agent_"):
            last = n
        assert (
            n in desc
            and s["lines"]
            and max(s["lines"]) <= len(files[s["f"]].splitlines())
        )
        fn = s["fn"]
        ss.append(
            dict(
                **s,
                node=n,
                title=fn.replace("_", " ").strip().capitalize(),
                why=notes.get(fn, desc[n]),
                value=json.dumps(s["state"], ensure_ascii=False)[:280]
                if s["state"]
                else s["f"],
            )
        )
    chapters.append(
        dict(
            name=r["name"],
            q=r["request"].get("question", r["name"]),
            why="Recorded against a disposable synthetic database. Expand the response, row changes and measured spans below.",
            record=r,
            steps=ss,
        )
    )
payload = json.dumps(
    dict(files=files, chapters=chapters, descriptions=desc), ensure_ascii=False
).replace("<", "\\u003c")
save(L / "explorer.html", read(L / "view.html").replace("/*DATA*/", payload))
guide = (
    read(ROOT / "README.md")
    + "\n\n![Architecture](architecture.svg)\n\n"
    + read(L / "handbook.md")
)
guide += "\n\n## Seven worked requests\n"
for a in agents:
    r = next(x for x in records if x["name"] == a["title"])
    guide += (
        "\n### "
        + a["title"]
        + "\n\n"
        + a["rule"]
        + "\n\nOpen `agents/"
        + a["id"]
        + ".py` and compare the calculation with this recorded response."
        + block(r["answer"])
    )
    guide += "The recorded call sequence includes the following application frames. Repeated entries show control returning to a function.\n\n"
    ch = next(x for x in chapters if x["name"] == a["title"])
    guide += (
        "\n".join(
            "- `"
            + s["f"]
            + "` · "
            + s["fn"]
            + " · lines "
            + ", ".join(map(str, s["lines"]))
            for s in ch["steps"]
        )
        + "\n"
    )
guide += "\n## Recorded request catalogue\n\n|Scenario|Endpoint|HTTP|Observed groups|\n|---|---|---:|---:|\n"
for ch in chapters[2:]:
    r = ch["record"]
    guide += f"|{ch['name']}|{r['path']}|{r['status']}|{len(ch['steps'])}|\n"
guide += (
    "\n## Evaluation results\n"
    + block(load(L / "benchmark.json"))
    + "\n## Source index\n\n"
    + "".join(
        "- `" + f + "` · " + str(len(s.splitlines())) + " lines\n"
        for f, s in sorted(files.items())
    )
)
save(L / "Engineering-Guide.md", guide)
md = markdown.Markdown(
    extensions=["tables", "fenced_code", "toc"],
    extension_configs={"toc": {"toc_depth": 2}},
)
body = md.convert(guide).replace(
    '<img alt="Architecture" src="architecture.svg" />',
    '<div style="max-width:680px;margin:auto">'
    + read(L / "architecture.svg")
    + "</div>",
)
save(
    L / "guide.html",
    '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'
    + html.escape(C["title"])
    + "</title><style>"
    + read(L / "guide.css")
    + "</style><header>"
    + html.escape(C["brand"])
    + ' / Engineering handbook</header><main><aside><button onclick="window.print()">Print or save PDF</button>'
    + md.toc
    + "</aside><article>"
    + body
    + "</article></main></html>",
)
print(len(chapters), "chapters", sum(len(x["steps"]) for x in chapters), "steps")
