import re
from agents.shared import answer, excerpt


def calculate(q, d):
    return (
        "Potential duties: "
        + (
            " | ".join(
                s.strip()
                for s in excerpt(q, d).split(".")
                if re.search(r"\b(must|shall|will)\b", s, re.I)
            )
            or "none detected"
        )
        + "."
    )


async def run(state):
    return await answer(state, "obligations", calculate)
