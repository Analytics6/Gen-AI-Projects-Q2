import re
from mcp_tools import call
from rag import Hybrid
from telemetry import span


def require(ok):
    if not ok:
        raise ValueError("Check the input range and units.")


def numbers(q, defaults, count):
    values = [float(v) for v in re.findall(r"[-+]?\d+(?:\.\d+)?", q.replace(",", ""))]
    if not values:
        return defaults
    require(len(values) == count)
    return values


def excerpt(q, d):
    return q.split("::", 1)[1].strip() if "::" in q else d["text"]


async def answer(state, key, calculate):
    with span("agent." + key):
        record = await call(state["owner"], "snapshot")
        with span("retrieve." + key):
            doc = Hybrid(kind=key).invoke(state["question"])[0]
        try:
            fact = calculate(state["question"], record)
        except (ValueError, OverflowError, ZeroDivisionError):
            fact = "Check the input count, range and units against the example. No estimate was produced."
        return dict(
            pending=state["pending"][1:],
            facts=state["facts"] + [fact + " [" + doc.metadata["id"] + "]"],
            sources=state["sources"] + [doc.metadata],
        )
