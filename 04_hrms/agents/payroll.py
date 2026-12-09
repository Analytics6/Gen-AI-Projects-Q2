from agents.shared import answer


def calculate(q, d):
    return f"Illustrative net pay INR {d['gross']-d['deductions']:,}."


async def run(state):
    return await answer(state, "payroll", calculate)
