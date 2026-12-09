from agents.shared import answer


def calculate(q, d):
    return f"Illustrative amount INR {min(d['limit'],max(0,d['loss']-d['deductible'])):,}. Reported loss {d['loss']}, deductible {d['deductible']}, limit {d['limit']}. No entitlement established."


async def run(state):
    return await answer(state, "estimate", calculate)
