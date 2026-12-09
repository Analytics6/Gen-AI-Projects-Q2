from agents.shared import answer


def calculate(q, d):
    return f"Monthly surplus INR {d['income']-d['spending']:,} before unrecorded costs."


async def run(state):
    return await answer(state, "budget", calculate)
