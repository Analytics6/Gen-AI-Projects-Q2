from agents.shared import answer


def calculate(q, d):
    return "Overlapping hour windows: " + str(
        [
            (a, b)
            for i, a in enumerate(d["windows"])
            for b in d["windows"][i + 1 :]
            if max(a[0], b[0]) < min(a[1], b[1])
        ]
    )


async def run(state):
    return await answer(state, "changes", calculate)
