from agents.shared import answer, excerpt


def calculate(q, d):
    return (
        "Checklist terms absent from this excerpt: "
        + (
            ", ".join(w for w in d["checklist"] if w not in excerpt(q, d).lower())
            or "none"
        )
        + ". Review the full agreement."
    )


async def run(state):
    return await answer(state, "compliance", calculate)
