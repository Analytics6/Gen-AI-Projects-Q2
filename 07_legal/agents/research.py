from agents.shared import answer, excerpt


def calculate(q, d):
    a, b = [
        set(s.strip() for s in x.split(".") if s.strip())
        for x in [d["baseline"], excerpt(q, d)]
    ]
    return "Added: " + str(sorted(b - a)) + " Removed: " + str(sorted(a - b))


async def run(state):
    return await answer(state, "research", calculate)
