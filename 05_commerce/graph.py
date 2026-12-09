import re, importlib
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from seed import C
from telemetry import span
from business_rules import finish


class State(TypedDict, total=False):
    owner: str
    question: str
    routes: list
    pending: list
    sources: list
    facts: list
    answer: str
    valid: bool
    mode: str


def supervisor(s):
    with span("supervisor") as info:
        q = s["question"].split("::")[0].lower()
        routes = [
            a["id"]
            for a in C["agents"]
            if any(
                re.search(r"\b" + re.escape(w) + r"(?:s|es|ing|d)?\b", q)
                for w in a["keywords"].split()
            )
        ]
        info["routes"] = routes
        return dict(routes=routes, pending=routes, facts=[], sources=[])


def next_node(s):
    return s["pending"][0] if s["pending"] else "validate"


def build():
    g = StateGraph(State)
    g.add_node("supervisor", supervisor)
    g.add_edge(START, "supervisor")
    nodes = ["supervisor"]
    for a in C["agents"]:
        k = a["id"]
        g.add_node(k, importlib.import_module("agents." + k).run)
        nodes.append(k)
    g.add_node("validate", finish)
    for k in nodes:
        g.add_conditional_edges(k, next_node, nodes[1:] + ["validate"])
    g.add_edge("validate", END)
    return g.compile()


assistant = build()
