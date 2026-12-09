from agents.shared import answer


def calculate(q, d):
    return f"Remaining demo allowance INR {d['allowance']-d['used']:,}."


async def run(state):
    return await answer(state, "benefits", calculate)
