from agents.shared import answer


def calculate(q, d):
    return (
        "Units: "
        + ", ".join(f"{k} {name} {qty}" for k, name, _, qty in d["catalog"])
        + "."
    )


async def run(state):
    return await answer(state, "stock", calculate)
