from agents.shared import answer


def calculate(q, d):
    return d["referral"] + "."


async def run(state):
    return await answer(state, "referrals", calculate)
