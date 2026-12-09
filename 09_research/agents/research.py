from agents.shared import answer


def calculate(q, d):
    return "One fictional business, four quarterly sales totals in INR and the latest regional split. No external research feed."


async def run(state):
    return await answer(state, "research", calculate)
