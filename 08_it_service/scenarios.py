"""Generate and replay 100 independent synthetic records without mutating live accounts."""

from copy import deepcopy
import importlib, json
from seed import C, DATA


def sample(i):
    d = deepcopy(C["sample"])
    d.update(
        incident=f"INC-{100+i}",
        impact=1 + i % 3,
        urgency=1 + (i // 3) % 3,
        elapsed=10 + 5 * i,
        assets=[f"LT-{500+i}"],
    )
    return d


def run(record):
    return {
        a["id"]: importlib.import_module("agents." + a["id"]).calculate(
            "use sample defaults", record
        )
        for a in C["agents"]
    }


def generate():
    with (DATA / "scenarios.jsonl").open("w", encoding="utf8") as out:
        for i in range(100):
            d = sample(i)
            out.write(
                json.dumps(dict(id=f"S{i+1:03}", record=d, expected=run(d))) + "\n"
            )


def replay():
    n = 0
    for line in (DATA / "scenarios.jsonl").read_text(encoding="utf8").splitlines():
        x = json.loads(line)
        assert run(x["record"]) == x["expected"], x["id"]
        n += 1
    assert n == 100
    print(n, "scenario snapshots matched")


if __name__ == "__main__":
    import sys

    if "--generate" in sys.argv:
        generate()
    replay()
