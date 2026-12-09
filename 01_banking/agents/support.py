from agents.shared import answer


def calculate(q, d):
    return "Use Requests to ask for a statement or repayment review."


async def run(state):
    return await answer(state, "support", calculate)
