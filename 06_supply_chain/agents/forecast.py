from agents.shared import answer


def calculate(q, d):
    return f"Mean demand {sum(d['daily'])/len(d['daily']):.2f} units per day over the last week."


async def run(state):
    return await answer(state, "forecast", calculate)
