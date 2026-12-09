from datetime import date, timedelta
from agents.shared import answer


def calculate(q, d):
    return f"Review by {date.fromisoformat(d['expiry'])-timedelta(days=d['notice'])}, assuming {d['notice']} calendar days before expiry."


async def run(state):
    return await answer(state, "renewal", calculate)
