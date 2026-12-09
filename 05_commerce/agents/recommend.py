import re
from agents.shared import answer, numbers


def calculate(q, d):
    cap = numbers(q, [100000], 1)[0]
    terms = set(re.findall("[a-z]+", q.lower())) - {
        "recommend",
        "under",
        "product",
        "products",
        "show",
        "me",
        "a",
        "for",
        "please",
        "my",
        "available",
        "find",
        "shop",
        "budget",
        "inr",
        "rs",
        "below",
    }
    items = sorted(
        (
            x
            for x in d["catalog"]
            if x[3] > 0
            and x[2] <= cap
            and (not terms or terms.intersection(x[1].lower().split()))
        ),
        key=lambda x: (-len(terms.intersection(x[1].lower().split())), x[2]),
    )
    return (
        "Available matches: "
        + (
            "; ".join(f"{k} {name} INR {price}" for k, name, price, _ in items)
            or "none within the supplied filters"
        )
        + "."
    )


async def run(state):
    return await answer(state, "recommend", calculate)
