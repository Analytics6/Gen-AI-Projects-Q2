from agents.shared import answer


def calculate(q, d):
    return f"{d['points']} points, equivalent to {d['points']//100} whole demo voucher units."


async def run(state):
    return await answer(state, "rewards", calculate)
