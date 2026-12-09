from seed import C, DATA, ROOT
from copy import deepcopy
from importlib import import_module


def calc(k, q, d):
    return import_module("agents." + k).calculate(q, d)


def test_reference_calculation():
    d = deepcopy(C["sample"])
    assert "P1" in calc("recommend", "headphones under 3000", d) and "P3" not in calc(
        "recommend", "headphones under 3000", d
    )


def test_artifacts():
    assert len(list((DATA / "pdfs").glob("*.pdf"))) == 50
    assert len((DATA / "scenarios.jsonl").read_text().splitlines()) == 100
    for f in [
        "portal/out/index.html",
        "learning/explorer.html",
        "learning/guide.html",
        "README.md",
    ]:
        assert (ROOT / f).stat().st_size > 500
