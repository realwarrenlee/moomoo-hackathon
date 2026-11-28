import json

import pytest
from fastapi.testclient import TestClient

from app.dashboard.recorded import ROUTES, create_recorded_app


def test_recorded_demo_is_offline_loopback_and_get_only(tmp_path, monkeypatch):
    import socket

    def forbidden(*args, **kwargs):
        raise AssertionError("Recorded demo attempted a network connection")

    monkeypatch.setattr(socket, "create_connection", forbidden)
    path = tmp_path / "capture.json"
    path.write_text(json.dumps({"responses": {
        name: {"state": "RECORDED_PAPER", "read_only": True} for name in ROUTES
    }}))
    app = create_recorded_app(path)
    with TestClient(app, client=("127.0.0.1", 12345)) as client:
        for name in ROUTES:
            assert client.get(f"/api/v1/{name}").json()["state"] == "RECORDED_PAPER"
        assert client.post("/api/v1/orders").status_code == 405
        assert client.get("/api/v1/orders").status_code == 404
    with TestClient(app, client=("203.0.113.1", 12345)) as client:
        assert client.get("/api/v1/overview").status_code == 403


def test_incomplete_recorded_capture_is_rejected(tmp_path):
    path = tmp_path / "capture.json"
    path.write_text('{"responses": {}}')
    with pytest.raises(ValueError, match="all seven"):
        create_recorded_app(path)


def test_submission_capture_matches_public_contracts():
    from app.dashboard import api
    from app.dashboard.recorded import CAPTURE

    models = {
        "health": api.HealthResponse, "overview": api.OverviewResponse,
        "portfolio": api.PortfolioResponse, "risk": api.RiskResponse,
        "agents": api.AgentsResponse, "analytics": api.AnalyticsResponse,
        "audit": api.AuditResponse,
    }
    responses = json.loads(CAPTURE.read_text(encoding="utf-8"))["responses"]
    assert responses["health"]["state"] == "RECORDED_PAPER"
    for name, model in models.items():
        parsed = model.model_validate(responses[name])
        assert parsed.read_only is True
    assert responses["risk"]["execution_locked"] is True
    assert responses["overview"]["safety"]["order_writes_enabled"] is False
