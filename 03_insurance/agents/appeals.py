from agents.shared import answer


def calculate(q, d):
    return (
        "Request claim appeal and quote "
        + d["reference"]
        + " with the reason for reconsideration."
    )


async def run(state):
    return await answer(state, "appeals", calculate)
