from agents.shared import answer


def calculate(q, d):
    return d["report"] + ". Contact the care team for interpretation."


async def run(state):
    return await answer(state, "reports", calculate)
