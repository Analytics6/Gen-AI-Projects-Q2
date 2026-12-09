from agents.shared import answer


def calculate(q, d):
    return f"Projected delay {max(0,d['projected']-d['scheduled'])} days."


async def run(state):
    return await answer(state, "logistics", calculate)
