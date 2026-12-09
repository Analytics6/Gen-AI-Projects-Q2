from agents.shared import answer


def calculate(q, d):
    return d["desk"] + "."


async def run(state):
    return await answer(state, "navigation", calculate)
