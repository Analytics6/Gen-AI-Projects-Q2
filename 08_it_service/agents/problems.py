from agents.shared import answer


def calculate(q, d):
    return (
        "Most frequent service: "
        + max(d["counts"], key=d["counts"].get)
        + " "
        + str(max(d["counts"].values()))
        + " incidents."
    )


async def run(state):
    return await answer(state, "problems", calculate)
