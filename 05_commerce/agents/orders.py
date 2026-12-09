from agents.shared import answer


def calculate(q, d):
    return "Orders: " + ", ".join(k + " " + v for k, v in d["orders"].items()) + "."


async def run(state):
    return await answer(state, "orders", calculate)
