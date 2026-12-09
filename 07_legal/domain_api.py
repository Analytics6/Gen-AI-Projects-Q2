"""Account-bound internal API. The client cannot select another owner."""

import json
from fastapi import FastAPI
from db import db


def domain_api(owner):
    app = FastAPI()

    @app.get("/snapshot")
    def snapshot():
        with db() as c:
            return json.loads(
                c.execute(
                    "SELECT payload FROM accounts WHERE name=?", (owner,)
                ).fetchone()[0]
            )

    return app
