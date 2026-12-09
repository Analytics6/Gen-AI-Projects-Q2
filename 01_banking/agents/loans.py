from agents.shared import answer, numbers, require


def calculate(q, d):
    p, r, n = numbers(q, [d["principal"], d["rate"], d["months"]], 3)
    require(0 < p <= 1e9 and 0 <= r <= 100 and 1 <= n <= 600 and n == int(n))
    i = r / 1200
    return f"Monthly EMI INR {(p/n if not i else p*i/(1-(1+i)**(-n))):,.2f} on {p:g} at {r:g}% for {n:g} months, excluding fees."


async def run(state):
    return await answer(state, "loans", calculate)
