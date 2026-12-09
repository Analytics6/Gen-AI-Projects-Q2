from agents.shared import answer


def calculate(q, d):
    return "Use Request report copy. A coordinator checks consent separately."


async def run(state):
    return await answer(state, "records", calculate)
