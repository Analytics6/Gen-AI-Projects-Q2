from agents.shared import answer


def calculate(q, d):
    return f"{d['logged']} of {d['scheduled']} hours logged. Difference {d['logged']-d['scheduled']:+} hours."


async def run(state):
    return await answer(state, "attendance", calculate)
