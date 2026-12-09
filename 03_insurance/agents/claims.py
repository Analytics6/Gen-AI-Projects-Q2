from agents.shared import answer


def calculate(q, d):
    return d["reference"] + " is " + d["status"] + "."


async def run(state):
    return await answer(state, "claims", calculate)
