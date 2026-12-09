from agents.shared import answer


def calculate(q, d):
    return f"Annual holding estimate INR {d['stock']*d['cost']*d['carrying']:,.2f}."


async def run(state):
    return await answer(state, "cost", calculate)
