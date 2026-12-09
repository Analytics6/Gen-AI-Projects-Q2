from agents.shared import answer


def calculate(q, d):
    return "Available courses: " + ", ".join(d["courses"]) + "."


async def run(state):
    return await answer(state, "learning", calculate)
