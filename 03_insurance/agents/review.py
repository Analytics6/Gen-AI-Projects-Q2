from agents.shared import answer


def calculate(q, d):
    return (
        "Repeated references for manual comparison: "
        + (
            ", ".join(
                sorted(k for k in set(d["references"]) if d["references"].count(k) > 1)
            )
            or "none"
        )
        + "."
    )


async def run(state):
    return await answer(state, "review", calculate)
