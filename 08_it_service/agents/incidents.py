from agents.shared import answer


def calculate(q, d):
    return f"{d['incident']} {d['status']}. Priority P{max(1,7-d['impact']-d['urgency'])} using impact {d['impact']} and urgency {d['urgency']} on scales of 1 to 3."


async def run(state):
    return await answer(state, "incidents", calculate)
