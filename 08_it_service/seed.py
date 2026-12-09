"""Rebuild the fictional handbook and user fixtures from the project specification."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
C = json.loads((DATA / "domain.json").read_text(encoding="utf8"))


def save(name, obj):
    (DATA / name).write_text(
        json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf8"
    )


def generate():
    records = {}
    for i, name in enumerate(["maya", "arjun", "ops"]):
        d = json.loads(json.dumps(C["sample"]))
        k = C["key"]
        if k == "banking":
            d["balance"] += i * 1200
        if k == "healthcare":
            d["visit"] = d["visit"].replace("16 ", str(16 + i) + " ")
        if k == "insurance":
            d["loss"] += i * 3000
        if k == "hrms":
            d["days"] -= i
        if k == "commerce":
            d["points"] += i * 100
        if k == "supply_chain":
            d["stock"] += i * 10
        if k == "legal":
            d["notice"] += i * 5
        if k == "it_service":
            d["elapsed"] += i * 20
        if k == "research":
            d["cost"] += i * 2000
        d["approved_requests"] = []
        records[name] = d
    save("accounts.json", records)
    docs = []
    for i, a in enumerate(C["agents"]):
        examples = [
            "Operating rule",
            "Worked example",
            "Input checklist",
            "Review procedure",
            "Evidence guide",
            "Exception handling",
            "Practice exercise",
        ]
        notes = [
            a["rule"],
            'Ask "'
            + a["example"]
            + '". Compare the answer against the signed-in sample record. '
            + a["expected"],
            "Use only fictional values. " + C["hint"],
            "Choose Requests, enter the requested detail and confirm. A separate staff account reviews the pending record. "
            + C["actions"][i % 3]
            + " requires "
            + C["inputs"][i % 3]
            + ".",
            "The account snapshot supplies changing values. This handbook supplies the method. Compare the cited page, record and trace before relying on a result.",
            "If a value is absent or an input fails validation, check units and retry with the worked example. Escalate uncertain interpretations to a reviewer.",
            'Run "'
            + a["example"]
            + '" as both sample users. Identify the selected specialist, compare the underlying records and explain whether the result should differ.',
        ]
        if i == 0:
            examples.append("Cross-team exercise")
            notes.append(
                'Combine this question with "'
                + C["agents"][1]["example"]
                + '". Verify both routes, both references and one trace.'
            )
        for j, (title, note) in enumerate(zip(examples, notes)):
            docs.append(
                dict(
                    id=f"D{len(docs)+1:03}",
                    kind=a["id"],
                    title=a["title"] + " / " + title,
                    body=note + " " + (a["rule"] if j else "") + " " + C["notice"],
                    example=a["example"],
                )
            )
    save("knowledge.json", docs)


if __name__ == "__main__":
    generate()
