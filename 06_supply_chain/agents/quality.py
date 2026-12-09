from agents.shared import answer


def calculate(q, d):
    return f"Rejected {d['rejected']} of {d['inspected']} units ({d['rejected']/d['inspected']:.1%})."


async def run(state):
    return await answer(state, "quality", calculate)
