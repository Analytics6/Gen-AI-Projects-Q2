from agents.shared import answer, excerpt


def calculate(q, d):
    return (
        "Terms present in excerpt: "
        + (
            ", ".join(
                w for w in ["retention", "deletion"] if w in excerpt(q, d).lower()
            )
            or "neither"
        )
        + ". Verify context."
    )


async def run(state):
    return await answer(state, "privacy", calculate)
