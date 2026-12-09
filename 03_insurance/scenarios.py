"""Generate and replay 100 independent synthetic records without mutating live accounts."""

from copy import deepcopy
import importlib, json
from seed import C, DATA


def sample(i):
    d = deepcopy(C["sample"])
    d.update(
        reference=f"CL-{800+i}",
        loss=1000 + 1300 * i,
        deductible=2000 + 500 * (i % 5),
        received=d["required"][: i % 4],
        paid=0,
        references=[f"CL-{800+i}"] * (1 + i % 2),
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
