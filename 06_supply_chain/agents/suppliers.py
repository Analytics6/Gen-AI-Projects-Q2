from agents.shared import answer


def calculate(q, d):
    return (
        "On-time ranking: "
        + ", ".join(
            f"{k} {a/b:.1%} of {b}"
            for k, (a, b) in sorted(
                d["vendors"].items(), key=lambda t: -t[1][0] / t[1][1]
            )
        )
        + "."
    )


async def run(state):
    return await answer(state, "suppliers", calculate)
