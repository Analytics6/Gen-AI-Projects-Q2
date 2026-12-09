from agents.shared import answer


def calculate(q, d):
    return "Standard delivery takes three to five working days after dispatch."


async def run(state):
    return await answer(state, "shipping", calculate)
