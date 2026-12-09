from agents.shared import answer


def calculate(q, d):
    return (
        "Regional sales in INR: "
        + ", ".join(
            f"{k} {v:,}" for k, v in sorted(d["regions"].items(), key=lambda t: -t[1])
        )
        + "."
    )


async def run(state):
    return await answer(state, "segments", calculate)
