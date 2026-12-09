from agents.shared import answer


def calculate(q, d):
    return "Assigned: " + ", ".join(d["assets"]) + "."


async def run(state):
    return await answer(state, "assets", calculate)
