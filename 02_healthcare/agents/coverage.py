from agents.shared import answer


def calculate(q, d):
    return d["coverage"] + ". No coverage guarantee."


async def run(state):
    return await answer(state, "coverage", calculate)
