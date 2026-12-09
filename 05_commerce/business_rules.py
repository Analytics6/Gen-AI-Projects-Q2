import os, json, secrets
from fastapi import HTTPException
from guardrails import validate
from rag import DOCS
from seed import C
from telemetry import span
from db import db, rows


def finish(s):
    with span("response.validate"):
        if not s["facts"]:
            return dict(
                answer="Please choose a specialist or use an example question. "
                + C["notice"],
                valid=False,
                mode="clarify",
            )
        try:
            facts = validate(s["facts"], s["sources"], {d["id"] for d in DOCS})
        except ValueError:
            return dict(
                answer="The response could not be verified. Ask a reviewer for help.",
                valid=False,
                mode="withheld",
                sources=[],
                facts=[],
            )
        mode = "local"
        if os.getenv("FIELD_LLM") == "openai" and len(facts) > 1:
            try:
                from langchain_openai import ChatOpenAI
                from langchain_core.prompts import ChatPromptTemplate

                chain = ChatPromptTemplate.from_messages(
                    [
                        (
                            "system",
                            "Return a JSON array of zero-based indices ranking the facts by relevance. Include each once.",
                        ),
                        ("human", "Question {q} Facts {facts}"),
                    ]
                ) | ChatOpenAI(
                    model=os.getenv("FIELD_MODEL", "gpt-4o-mini"),
                    timeout=8,
                    max_retries=0,
                )
                order = json.loads(
                    chain.invoke(dict(q=s["question"], facts=facts)).content
                )
                if sorted(order) != list(range(len(facts))):
                    raise ValueError()
                facts = [facts[i] for i in order]
                mode = "ranked"
            except Exception:
                mode = "local fallback"
        return dict(answer="\n\n".join(facts + [C["notice"]]), valid=True, mode=mode)


def require(ok, message):
    if not ok:
        raise HTTPException(409, message)


def apply(d, a, v, ref):
    """Run against a private copy at submission and again inside the approval transaction."""
    outcome = domain_change(d, a, v, ref)
    d["approved_requests"].append(dict(reference=ref, action=C["actions"][a], detail=v))
    return outcome or "Reviewer accepted this simulation. No external action was taken."


def domain_change(d, a, v, ref):
    v = v.upper()
    if a == 0:
        item = next((x for x in d["catalog"] if x[0] == v), None)
        require(item and item[3] > 0, "Choose an in-stock product ID.")
        item[3] -= 1
        d["orders"][ref.upper()] = "Processing"
        d.setdefault("items", {})[ref.upper()] = v
        return "Reserved one unit in this shopper simulation. Order " + ref.upper()
    require(
        d["orders"].get(v) == ("Processing" if a == 1 else "Delivered"),
        "Check the order ID and status.",
    )
    d["orders"][v] = "Cancelled" if a == 1 else "Return accepted"
    if a == 1 and v in d.get("items", {}):
        next(x for x in d["catalog"] if x[0] == d["items"][v])[3] += 1


def account(c, name):
    return json.loads(
        c.execute("SELECT payload FROM accounts WHERE name=?", (name,)).fetchone()[0]
    )


def submit(name, a, v, nonce):
    with db(True) as c:
        old = rows(c, "SELECT * FROM cases WHERE owner=? AND nonce=?", name, nonce)
        if old:
            require(
                (old[0]["action"], old[0]["detail"]) == (a, v),
                "Use a new request key for changed inputs.",
            )
            return old[0]["id"]
        ref = secrets.token_hex(6)
        apply(account(c, name), a, v, ref)
        c.execute(
            "INSERT INTO cases VALUES(?,?,?,?,?,?,?)",
            (ref, name, a, v, "Pending", "Awaiting staff review", nonce),
        )
        return ref


def decide(ref, approve, reviewer):
    with db(True) as c:
        found = rows(c, "SELECT * FROM cases WHERE id=?", ref)
        if not found:
            raise HTTPException(404, "Unknown request")
        x = found[0]
        require(
            x["status"] == "Pending" and x["owner"] != reviewer,
            "A separate reviewer and a pending request are required.",
        )
        outcome = "Declined without changing the account."
        if approve:
            d = account(c, x["owner"])
            outcome = apply(d, x["action"], x["detail"], ref)
            c.execute(
                "UPDATE accounts SET payload=? WHERE name=?",
                (json.dumps(d), x["owner"]),
            )
        c.execute(
            "UPDATE cases SET status=?,outcome=? WHERE id=?",
            ("Approved" if approve else "Declined", reviewer + " / " + outcome, ref),
        )
        return outcome
