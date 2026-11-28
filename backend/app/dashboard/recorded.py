"""Credential-free replay of a sanitized dashboard capture. No broker imports."""

import json
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

ROUTES = frozenset({"health", "overview", "portfolio", "risk", "agents", "analytics", "audit"})
CAPTURE = Path(__file__).resolve().parents[3] / "submission" / "dashboard.json"


def create_recorded_app(path: Path = CAPTURE) -> FastAPI:
    capture = json.loads(path.read_text(encoding="utf-8"))
    if set(capture["responses"]) != ROUTES:
        raise ValueError("Recorded capture must contain all seven dashboard responses")
    app = FastAPI(title="MooTrade recorded PAPER demo", docs_url=None, openapi_url=None)

    @app.middleware("http")
    async def local_read_only(request: Request, call_next):
        if request.client is None or request.client.host not in {"127.0.0.1", "::1"}:
            return JSONResponse({"detail": "Recorded demo is loopback-only"}, status_code=403)
        if request.method != "GET":
            return JSONResponse({"detail": "Recorded demo is read-only"}, status_code=405)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/api/v1/{name}")
    def recorded(name: str):
        if name not in ROUTES:
            raise HTTPException(status_code=404)
        return capture["responses"][name]

    return app


def app():
    """Uvicorn --factory entry point; never loads .env, credentials or a ledger."""
    return create_recorded_app()
