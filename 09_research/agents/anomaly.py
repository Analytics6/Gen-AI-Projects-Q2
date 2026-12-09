from agents.shared import answer, require


def calculate(q, d):
    base = sum(d["sales"][-4:-1]) / 3
    require(base != 0)
    delta = d["sales"][-1] / base - 1
    return f"Deviation {delta:.2%} against the preceding three periods. Review flag {abs(delta)>.2}."


async def run(state):
    return await answer(state, "anomaly", calculate)
