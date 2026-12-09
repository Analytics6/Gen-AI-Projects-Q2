from agents.shared import answer


def calculate(q, d):
    return f"INR {d['deposit']*(1+d['deposit_rate']/100)**d['years']:,.2f} after {d['years']} years at {d['deposit_rate']}%."


async def run(state):
    return await answer(state, "deposits", calculate)
