from agents.shared import answer


def calculate(q, d):
    return "Choose Request cancellation and enter a processing order ID."


async def run(state):
    return await answer(state, "support", calculate)
