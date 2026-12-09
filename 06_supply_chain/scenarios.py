"""Generate and replay 100 independent synthetic records without mutating live accounts."""

from copy import deepcopy
import importlib, json
from seed import C, DATA


def sample(i):
    d = deepcopy(C["sample"])
    d.update(
        stock=10 + 3 * i,
        inbound=i % 35,
        lead=2 + i % 9,
        daily=[8 + (i + j * 3) % 35 for j in range(7)],
        rejected=i % 13,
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
