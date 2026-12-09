from agents.shared import answer


def calculate(q, d):
    return f"{d['period']} sales INR {d['sales'][-1]:,}, preceding period {d['sales'][-2]:,}. Leading region {max(d['regions'],key=d['regions'].get)}. Synthetic sample only."


async def run(state):
    return await answer(state, "brief", calculate)
