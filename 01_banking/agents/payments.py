from agents.shared import answer


def calculate(q, d):
    return "Scheduled on the " + d["due"] + "."


async def run(state):
    return await answer(state, "payments", calculate)
