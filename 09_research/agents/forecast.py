from agents.shared import answer, numbers, require


def calculate(q, d):
    rate = numbers(q, [8], 1)[0]
    require(-100 <= rate <= 500)
    return f"Scenario sales INR {d['sales'][-1]*(1+rate/100):,.2f} assuming {rate:g}% change."


async def run(state):
    return await answer(state, "forecast", calculate)
