"""Shared FastAPI server factory — implements the standard bot HTTP interface (SDD-001 §6.2).

Every bot exposes: GET /health, GET /metrics, POST /run, GET /status/{run_id}
"""
from __future__ import annotations

import asyncio
import time
import uuid
from contextlib import asynccontextmanager
from typing import Any, Callable, Awaitable

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import PlainTextResponse, JSONResponse
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from shared.metrics import RUNS_TOTAL, RUN_DURATION, LAST_RUN_TIMESTAMP, BOT_HEALTH


# In-memory run registry — maps run_id → status dict.
# Sufficient for single-instance deployment; replace with Redis/DB for multi-replica.
_runs: dict[str, dict[str, Any]] = {}


def create_app(
    bot_id: str,
    version: str,
    run_func: Callable[..., Awaitable[Any]],
    run_kwargs_factory: Callable[[], dict[str, Any]],
) -> FastAPI:
    """
    Create a FastAPI application for a bot.

    Args:
        bot_id: e.g. "BOT-001"
        version: semantic version string
        run_func: the async run() coroutine from the bot's runner module
        run_kwargs_factory: zero-arg callable returning kwargs to pass to run_func
                            (evaluated at request time so config is fresh)
    """
    start_time = time.time()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        BOT_HEALTH.labels(bot_id=bot_id).set(1)
        yield
        BOT_HEALTH.labels(bot_id=bot_id).set(0)

    app = FastAPI(
        title=f"RPA Bot {bot_id}",
        version=version,
        lifespan=lifespan,
    )

    # ── GET /health ────────────────────────────────────────────────────────

    @app.get("/health")
    async def health() -> JSONResponse:
        last_run = max(
            (_runs[r]["started_at"] for r in _runs), default=None
        )
        last_run_id = max(
            _runs, key=lambda r: _runs[r]["started_at"], default=None
        ) if _runs else None

        return JSONResponse({
            "status": "ok",
            "bot_id": bot_id,
            "version": version,
            "uptime_seconds": round(time.time() - start_time),
            "last_run_id": last_run_id,
            "last_run_outcome": _runs[last_run_id]["outcome"] if last_run_id else None,
            "last_run_at": _runs[last_run_id]["completed_at"] if last_run_id else None,
        })

    # ── GET /metrics ───────────────────────────────────────────────────────

    @app.get("/metrics")
    async def metrics() -> PlainTextResponse:
        return PlainTextResponse(
            generate_latest().decode("utf-8"),
            media_type=CONTENT_TYPE_LATEST,
        )

    # ── POST /run ──────────────────────────────────────────────────────────

    @app.post("/run", status_code=202)
    async def trigger_run(background_tasks: BackgroundTasks) -> dict[str, str]:
        run_id = str(uuid.uuid4())
        _runs[run_id] = {
            "run_id": run_id,
            "bot_id": bot_id,
            "status": "running",
            "outcome": None,
            "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "completed_at": None,
            "error": None,
        }
        background_tasks.add_task(_execute_run, run_id, run_func, run_kwargs_factory, bot_id)
        return {"run_id": run_id, "status": "accepted"}

    # ── GET /status/{run_id} ───────────────────────────────────────────────

    @app.get("/status/{run_id}")
    async def run_status(run_id: str) -> dict[str, Any]:
        if run_id not in _runs:
            raise HTTPException(status_code=404, detail=f"Run {run_id} not found")
        return _runs[run_id]

    return app


async def _execute_run(
    run_id: str,
    run_func: Callable[..., Awaitable[Any]],
    run_kwargs_factory: Callable[[], dict[str, Any]],
    bot_id: str,
) -> None:
    t0 = time.monotonic()
    try:
        kwargs = run_kwargs_factory()
        result = await run_func(**kwargs)
        outcome = getattr(result, "outcome", "success")
        _runs[run_id]["status"] = "complete"
        _runs[run_id]["outcome"] = outcome
        _runs[run_id]["completed_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

        RUNS_TOTAL.labels(bot_id=bot_id, outcome=outcome).inc()
        LAST_RUN_TIMESTAMP.labels(bot_id=bot_id).set(time.time())

    except Exception as exc:
        _runs[run_id]["status"] = "complete"
        _runs[run_id]["outcome"] = "failed"
        _runs[run_id]["error"] = str(exc)
        _runs[run_id]["completed_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        RUNS_TOTAL.labels(bot_id=bot_id, outcome="failed").inc()
        BOT_HEALTH.labels(bot_id=bot_id).set(0)

    finally:
        duration = time.monotonic() - t0
        RUN_DURATION.labels(bot_id=bot_id).observe(duration)
