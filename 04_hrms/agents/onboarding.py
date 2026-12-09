from agents.shared import answer


def calculate(q, d):
    return "Outstanding: " + ", ".join(d["tasks"]) + "."


async def run(state):
    return await answer(state, "onboarding", calculate)
