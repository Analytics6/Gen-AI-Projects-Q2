"""Exercise both additional action types using a separate synthetic member."""

from test_app import client, login
import pytest


@pytest.mark.parametrize(
    "action,detail", list(enumerate(["Quarter report", "Sales brief"], 1))
)
def test_other_actions(client, action, detail):
    login(client, "arjun")
    r = client.post(
        "/api/requests",
        json=dict(action=action, detail=detail, nonce="workflow-" + str(action)),
    )
    assert r.status_code == 200, r.text
    ref = r.json()["id"]
    login(client, "ops")
    assert (
        client.post("/api/review", json=dict(id=ref, approve=True)).status_code == 200
    )
    login(client, "arjun")
    assert any(
        x["reference"] == ref
        for x in client.get("/api/me").json()["record"]["approved_requests"]
    )
