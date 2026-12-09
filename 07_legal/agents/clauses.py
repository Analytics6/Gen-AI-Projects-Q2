import re
from agents.shared import answer, excerpt


def calculate(q, d):
    return (
        "Candidate clauses: "
        + (
            " | ".join(
                x
                for x in excerpt(q, d).split(".")
                if re.search(r"\b(shall|must)\b", x, re.I)
            )
            or "no explicit shall or must found"
        )
        + "."
    )


async def run(state):
    return await answer(state, "clauses", calculate)
