import time
import secrets
import logging
import json
from contextvars import ContextVar
from contextlib import contextmanager
from db import db, rows

trace = ContextVar("trace", default="")
parent = ContextVar("parent", default="")
log = logging.getLogger("uvicorn.error")


@contextmanager
def span(name):
    ident = secrets.token_hex(8)
    previous = parent.get()
    token = parent.set(ident)
    start = time.perf_counter()
    info = {"status": "ok"}
    try:
        yield info
    except Exception as exc:
        info.update(status="error", error=type(exc).__name__)
        raise
    finally:
        parent.reset(token)
        event = dict(
            trace=trace.get(),
            span=ident,
            parent=previous,
            name=name,
            ms=round(1000 * (time.perf_counter() - start), 2),
            status=info["status"],
            at=time.time(),
            detail=json.dumps(info),
        )
        log.info(json.dumps(event))
        try:
            with db() as c:
                c.execute(
                    "INSERT INTO spans VALUES(?,?,?,?,?,?,?,?)", tuple(event.values())
                )
        except Exception:
            log.exception("Span storage failed")


def stats():
    with db() as c:
        recent = rows(c, "SELECT * FROM spans ORDER BY at DESC LIMIT 160")
        totals = rows(
            c,
            "SELECT name,status,count(*) AS n,sum(ms) AS total FROM spans GROUP BY name,status",
        )
        roots = rows(c, "SELECT ms,status FROM spans WHERE parent='' ORDER BY ms")
    return dict(
        recent=recent,
        totals=totals,
        requests=len(roots),
        errors=sum(r["status"] == "error" for r in roots),
        p95=roots[(95 * len(roots) - 1) // 100]["ms"] if roots else 0,
    )
