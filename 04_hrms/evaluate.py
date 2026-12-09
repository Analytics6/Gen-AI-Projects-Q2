"""Score the saved HTTP runs. Re-record after backend edits before evaluating."""

from seed import C, ROOT
import json


def evaluate():
    folder = ROOT / "learning"
    records = json.loads((folder / "recordings.json").read_text(encoding="utf8"))
    results = []
    for a in C["agents"]:
        r = next(x for x in records if x["name"] == a["title"])
        h = r["answer"]
        results.append(
            dict(
                question=a["example"],
                routes=h["routes"],
                route_hit=a["id"] in h["routes"],
                reference_hit=any(
                    s["title"].startswith(a["title"] + " /")
                    and "[" + s["id"] + "]" in h["answer"]
                    for s in h["sources"]
                ),
                expected_text=a["expected"] in h["answer"],
                validated=h["valid"],
            )
        )
    scores = {
        k: sum(x[k] for x in results) / len(results)
        for k in ["route_hit", "reference_hit", "expected_text", "validated"]
    }
    (folder / "benchmark.json").write_text(
        json.dumps(dict(scores=scores, cases=results), indent=2), encoding="utf8"
    )
    print(scores)
    if min(scores.values()) < 1:
        raise SystemExit("Inspect learning/benchmark.json")


if __name__ == "__main__":
    evaluate()
