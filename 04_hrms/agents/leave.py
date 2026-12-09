from agents.shared import answer


def calculate(q, d):
    return f"{d['days']} whole leave days remain."


async def run(state):
    return await answer(state, "leave", calculate)
