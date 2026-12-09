from agents.shared import answer


def calculate(q, d):
    return (
        "Eligible for simulated return review: "
        + (", ".join(k for k, v in d["orders"].items() if v == "Delivered") or "none")
        + "."
    )


async def run(state):
    return await answer(state, "returns", calculate)
