from agents.shared import answer


def calculate(q, d):
    return f"Signed SLA minutes remaining {d['target']-d['elapsed']}. Negative means overdue."


async def run(state):
    return await answer(state, "sla", calculate)
