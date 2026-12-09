from agents.shared import answer


def calculate(q, d):
    return (
        f"Period growth {d['sales'][-1]/d['sales'][-2]-1:.2%}."
        if d["sales"][-2]
        else "Growth undefined with zero baseline."
    )


async def run(state):
    return await answer(state, "revenue", calculate)
