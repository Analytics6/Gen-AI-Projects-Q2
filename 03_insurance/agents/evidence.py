from agents.shared import answer


def calculate(q, d):
    return (
        "Outstanding: "
        + (", ".join(sorted(set(d["required"]) - set(d["received"]))) or "none")
        + "."
    )


async def run(state):
    return await answer(state, "evidence", calculate)
