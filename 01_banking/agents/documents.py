from agents.shared import answer


def calculate(q, d):
    return "Checklist: fictional income summary, demo identity reference and requested term."


async def run(state):
    return await answer(state, "documents", calculate)
