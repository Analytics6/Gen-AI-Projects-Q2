from agents.shared import answer


def calculate(q, d):
    return d["remote"] + "."


async def run(state):
    return await answer(state, "policy", calculate)
