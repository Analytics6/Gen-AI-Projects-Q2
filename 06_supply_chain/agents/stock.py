from agents.shared import answer


def calculate(q, d):
    return (
        f"{d['stock']*len(d['daily'])/sum(d['daily']):.2f} days on hand, excluding {d['inbound']} inbound units."
        if sum(d["daily"])
        else "No observed demand. Coverage undefined."
    )


async def run(state):
    return await answer(state, "stock", calculate)
