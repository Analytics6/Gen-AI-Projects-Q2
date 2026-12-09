from agents.shared import answer


def calculate(q, d):
    return f"Sample invoice balance INR {d['charges']-d['paid']}."


async def run(state):
    return await answer(state, "billing", calculate)
