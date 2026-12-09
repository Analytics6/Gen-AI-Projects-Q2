from agents.shared import answer


def calculate(q, d):
    return f"Fictional schedule limit INR {d['limit']:,} before review."


async def run(state):
    return await answer(state, "coverage", calculate)
