import math
from agents.shared import answer


def calculate(q, d):
    return f"Suggested order for {d['sku']}: {max(0,math.ceil(sum(d['daily'])/len(d['daily'])*(d['lead']+d['review'])+d['safety']-d['stock']-d['inbound']))} units including safety stock."


async def run(state):
    return await answer(state, "reorder", calculate)
