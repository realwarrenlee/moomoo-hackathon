"""Capture public read-only API models for a credential-free PAPER demonstration."""

import json
import os
from datetime import UTC, datetime
from pathlib import Path

from app.dashboard.data import DashboardPaths, DashboardService, LiveDashboardSource

ROOT = Path(__file__).resolve().parents[2]


def _recorded(value):
    if isinstance(value, dict):
        return {key: _recorded(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_recorded(item) for item in value]
    if value == "LIVE_BROKER_READ":
        return "RECORDED_REAL_BROKER_READ"
    if value == "LOCAL_CONTROLS":
        return "RECORDED_CONTROLS"
    if value == "LOCAL_LEDGER":
        return "RECORDED_LEDGER"
    return value


def main() -> None:
    paths = DashboardPaths.discover()
    if os.environ.get("ORDER_WRITES_ENABLED", "false").lower() != "false":
        raise SystemExit("Capture requires ORDER_WRITES_ENABLED=false")
    service = DashboardService(LiveDashboardSource(paths), paths)
    captured_at = datetime.now(UTC).isoformat()
    responses = {}
    for name in ("health", "overview", "portfolio", "risk", "agents", "analytics", "audit"):
        payload = _recorded(getattr(service, name)())
        if payload.get("state") == "LIVE":
            payload["state"] = "HISTORICAL"
        if name == "health":
            payload["state"] = "RECORDED_PAPER"
        if "warnings" in payload:
            payload["warnings"].insert(0, f"RECORDED PAPER DEMO captured {captured_at}; no current broker connection.")
        if name in {"overview", "portfolio", "risk"} and payload.get("account") is None:
            raise SystemExit("Capture aborted: authenticated read-only account evidence unavailable")
        responses[name] = payload
    output = ROOT / "submission" / "dashboard.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps({
        "captured_at_utc": captured_at,
        "notice": "Recorded real PAPER API responses; historical snapshots, never execution authority.",
        "responses": responses,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Recorded seven sanitized dashboard responses: {output}")


if __name__ == "__main__":
    main()
