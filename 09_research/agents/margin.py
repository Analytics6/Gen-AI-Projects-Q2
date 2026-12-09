from agents.shared import answer


def calculate(q, d):
    return (
        f"Gross margin {1-d['cost']/d['sales'][-1]:.2%}."
        if d["sales"][-1]
        else "Margin undefined with zero sales."
    )


async def run(state):
    return await answer(state, "margin", calculate)
