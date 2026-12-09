from agents.shared import answer


def calculate(q, d):
    return "Submit a role and business justification. Approval only records a simulated decision."


async def run(state):
    return await answer(state, "access", calculate)
