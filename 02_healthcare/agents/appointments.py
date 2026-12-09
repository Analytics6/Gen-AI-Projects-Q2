from agents.shared import answer


def calculate(q, d):
    return (
        "Fictional visit on "
        + d["visit"].replace(" 10:30", " at 10:30")
        + ". Use Requests for scheduling changes."
    )


async def run(state):
    return await answer(state, "appointments", calculate)
