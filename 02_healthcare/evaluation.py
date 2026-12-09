"""Local evaluation is always available. External telemetry is opt-in."""

import os
import time
import uuid
import logging
import httpx
from telemetry import span
from db import db, rows


def measure(result):
    refs = result["sources"]
    cited = sum("[" + r["id"] + "]" in result["answer"] for r in refs)
    return dict(
        citation_coverage=cited / len(refs) if refs else 0.0,
        validated=int(result["valid"]),
        source_count=len(refs),
        agent_count=len(result["routes"]),
        fallback=int(result["mode"] == "local fallback"),
    )


def mlflow(metrics, trace):
    url = os.getenv("MLFLOW_TRACKING_URI", "").rstrip("/")
    if not url:
        return
    with httpx.Client(base_url=url + "/api/2.0/mlflow/", timeout=4) as c:

        def post(path, data):
            r = c.post(path, json=data)
            r.raise_for_status()
            return r.json()

        now = int(time.time() * 1000)
        run = post(
            "runs/create",
            dict(
                experiment_id=os.getenv("MLFLOW_EXPERIMENT_ID", "0"),
                start_time=now,
                tags=[dict(key="workspace.trace", value=trace)],
            ),
        )["run"]["info"]["run_id"]
        post(
            "runs/log-batch",
            dict(
                run_id=run,
                metrics=[
                    dict(key=k, value=float(v), timestamp=now, step=0)
                    for k, v in metrics.items()
                ],
                params=[],
                tags=[],
            ),
        )
        post(
            "runs/update",
            dict(run_id=run, status="FINISHED", end_time=int(time.time() * 1000)),
        )


def export(metrics, trace, run_id=None):
    if os.getenv("MLFLOW_TRACKING_URI"):
        try:
            with span("export.mlflow"):
                mlflow(metrics, trace)
        except Exception:
            logging.warning("MLflow export failed for %s", trace)
    if run_id and os.getenv("LANGSMITH_TRACING", "").lower() == "true":
        try:
            from langsmith import Client

            with span("export.langsmith"):
                client = Client()
                for key, value in metrics.items():
                    client.create_feedback(
                        run_id=uuid.UUID(run_id), key=key, score=float(value)
                    )
        except Exception:
            logging.warning("LangSmith feedback export failed for %s", trace)


def summary():
    with db() as c:
        return rows(
            c,
            "SELECT count(*) AS answers,avg(coverage) AS citation_coverage,avg(valid) AS validation_rate,count(rating) AS ratings,avg(rating) AS helpful_rate FROM evaluations",
        )[0]
