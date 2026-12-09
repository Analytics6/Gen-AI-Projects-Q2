from agents.shared import answer


def calculate(q, d):
    return f"Available sample balance INR {d['balance']:,}."


async def run(state):
    return await answer(state, "accounts", calculate)
