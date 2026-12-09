from agents.shared import answer, excerpt


def calculate(q, d):
    return (
        "Counsel review needed. Unlimited wording detected."
        if "unlimited" in excerpt(q, d).lower()
        else "No literal unlimited wording found. Verify cap, exceptions and scope."
    )


async def run(state):
    return await answer(state, "liability", calculate)
