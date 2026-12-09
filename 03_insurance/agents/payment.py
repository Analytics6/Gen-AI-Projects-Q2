from agents.shared import answer


def calculate(q, d):
    return f"Recorded demo payments INR {d['paid']}."


async def run(state):
    return await answer(state, "payment", calculate)
