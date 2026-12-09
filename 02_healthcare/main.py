"""Same-origin gateway for the portal, scoped records, reviews and learning materials."""

import hashlib, json, os, secrets, time, uuid, re
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from seed import C, ROOT, DATA
from db import db, rows, digest, init
from telemetry import trace, span, stats
from graph import assistant
from guardrails import clean
from rag import index, DOCS
from business_rules import submit, decide, account
from evaluation import measure, export, summary

COOKIE = "session_" + C["key"]


@asynccontextmanager
async def lifespan(app):
    init()
    index()
    yield


app = FastAPI(title=C["title"], lifespan=lifespan)


@app.middleware("http")
async def observe(req: Request, call_next):
    tid = secrets.token_hex(16)
    token = trace.set(tid)
    try:
        with span(req.method + " " + req.url.path[:100]) as info:
            if (
                req.method != "GET"
                and req.headers.get("sec-fetch-site") == "cross-site"
            ):
                return Response(status_code=403)
            res = await call_next(req)
            res.headers["X-Trace-ID"] = tid
            if req.url.path.startswith("/api/"):
                res.headers["Cache-Control"] = "no-store"
            info.update(
                code=res.status_code, status="error" if res.status_code >= 400 else "ok"
            )
            return res
    finally:
        trace.reset(token)


def key(s):
    return hashlib.sha256(s.encode()).hexdigest()


def user(req: Request):
    with db() as c:
        result = rows(
            c,
            "SELECT a.name,a.role FROM sessions s JOIN accounts a ON a.name=s.owner WHERE s.token=? AND s.expires>?",
            key(req.cookies.get(COOKIE, "")),
            time.time(),
        )
    if not result:
        raise HTTPException(401, "Sign in first.")
    return result[0]


def staff(u=Depends(user)):
    if u["role"] != "staff":
        raise HTTPException(403, "Staff access required.")
    return u


class Login(BaseModel):
    name: str = Field(max_length=40)
    password: str = Field(max_length=150)


class Chat(BaseModel):
    question: str = Field(max_length=1200)


class Action(BaseModel):
    action: int = Field(ge=0, le=2)
    detail: str = Field(min_length=1, max_length=300)
    nonce: str = Field(min_length=8, max_length=80)


class Review(BaseModel):
    id: str
    approve: bool


class Feedback(BaseModel):
    trace: str
    helpful: bool


@app.get("/api/config")
def config():
    return {
        **{k: v for k, v in C.items() if k not in ["sample", "example_detail"]},
        "docs": [{k: d[k] for k in ["id", "kind", "title"]} for d in DOCS],
    }


@app.get("/api/health")
def health():
    with db() as c:
        c.execute("SELECT 1")
    return dict(documents=index().count(), project=C["key"])


@app.post("/api/login")
def login(x: Login, res: Response):
    with db(True) as c:
        r = rows(c, "SELECT * FROM accounts WHERE name=?", x.name)
        if not r or not secrets.compare_digest(
            r[0]["pw"], digest(x.password, r[0]["salt"])
        ):
            raise HTTPException(401, "Invalid demo login.")
        token = secrets.token_urlsafe(32)
        c.execute("DELETE FROM sessions WHERE expires<=?", (time.time(),))
        c.execute(
            "INSERT INTO sessions VALUES(?,?,?)",
            (key(token), x.name, time.time() + 28800),
        )
    res.set_cookie(
        COOKIE,
        token,
        httponly=True,
        samesite="strict",
        secure=os.getenv("FIELD_HTTPS") == "1",
        max_age=28800,
    )
    return {"ok": True}


@app.post("/api/logout")
def logout(req: Request, res: Response):
    with db(True) as c:
        c.execute(
            "DELETE FROM sessions WHERE token=?", (key(req.cookies.get(COOKIE, "")),)
        )
    res.delete_cookie(COOKIE)
    return {"ok": True}


@app.get("/api/me")
def me(u=Depends(user)):
    with db() as c:
        history = []
        for r in rows(
            c,
            "SELECT payload FROM conversations WHERE owner=? ORDER BY created DESC LIMIT 25",
            u["name"],
        ):
            h = json.loads(r["payload"])
            h["spans"] = rows(
                c,
                "SELECT span,name,ms,status FROM spans WHERE trace=? ORDER BY at",
                h["trace"],
            )
            history.append(h)
        cases = (
            rows(c, "SELECT * FROM cases")
            if u["role"] == "staff"
            else rows(c, "SELECT * FROM cases WHERE owner=?", u["name"])
        )
        return dict(**u, history=history, cases=cases, record=account(c, u["name"]))


@app.post("/api/chat")
async def chat(x: Chat, tasks: BackgroundTasks, u=Depends(user)):
    with span("input.screen"):
        q = clean(x.question)
    tid = trace.get()
    rid = uuid.uuid4()
    if C["key"] == "healthcare" and re.search(
        r"emergency|chest pain|cannot breathe|suicid|overdose", q, re.I
    ):
        result = dict(
            answer="For a possible emergency contact local emergency services now. This demonstration cannot provide urgent care.",
            sources=[],
            routes=[],
            valid=False,
            mode="redirect",
        )
    else:
        with span("graph.invoke"):
            result = await assistant.ainvoke(
                dict(owner=u["name"], question=q),
                config=dict(
                    run_id=rid, recursion_limit=18, metadata={"request_trace": tid}
                ),
            )
    h = dict(
        question=q,
        trace=tid,
        **{k: result[k] for k in ["routes", "sources", "answer", "valid", "mode"]},
    )
    m = measure(h)
    with db(True) as c:
        c.execute(
            "INSERT INTO conversations VALUES(?,?,?,?,?)",
            (tid, u["name"], time.time(), json.dumps(h), str(rid)),
        )
        c.execute(
            "INSERT INTO evaluations VALUES(?,?,?,NULL)",
            (tid, m["citation_coverage"], int(h["valid"])),
        )
    tasks.add_task(export, m, tid, str(rid) if h["mode"] != "redirect" else None)
    return h


@app.post("/api/feedback")
def feedback(x: Feedback, tasks: BackgroundTasks, u=Depends(user)):
    with db(True) as c:
        found = rows(
            c,
            "SELECT run_id FROM conversations WHERE trace=? AND owner=?",
            x.trace,
            u["name"],
        )
        if not found:
            raise HTTPException(404, "Unknown answer.")
        c.execute(
            "UPDATE evaluations SET rating=? WHERE trace=?", (int(x.helpful), x.trace)
        )
    tasks.add_task(export, {"helpful": int(x.helpful)}, x.trace, found[0]["run_id"])
    return {"ok": True}


@app.post("/api/requests")
def request_action(x: Action, u=Depends(user)):
    if u["role"] == "staff":
        raise HTTPException(403, "Use a member account.")
    return dict(id=submit(u["name"], x.action, clean(x.detail), x.nonce))


@app.post("/api/review")
def review(x: Review, u=Depends(staff)):
    return dict(outcome=decide(x.id, x.approve, u["name"]))


@app.get("/api/ops")
def ops(u=Depends(staff)):
    return dict(**stats(), metrics=summary())


@app.get("/api/pdf/{ref}")
def pdf(ref: str, u=Depends(user)):
    if ref not in {d["id"] for d in DOCS}:
        raise HTTPException(404)
    return FileResponse(DATA / "pdfs" / (ref + ".pdf"))


@app.get("/learn/{page}")
def learn(page: str):
    if page not in ["guide", "explorer"]:
        raise HTTPException(404)
    return FileResponse(ROOT / "learning" / (page + ".html"))


app.mount("/", StaticFiles(directory=ROOT / "portal/out", html=True), name="portal")
