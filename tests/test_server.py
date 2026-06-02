"""Tests del servidor FastAPI con TestClient (sin red, sin LLM)."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from recepcion_ia.server import create_app


def _client(tmp_path: Path) -> TestClient:
    app = create_app(data_path=tmp_path / "calls.json", use_live=False)
    return TestClient(app)


def test_verticals_endpoint(tmp_path: Path) -> None:
    client = _client(tmp_path)
    res = client.get("/api/verticals")
    assert res.status_code == 200
    assert "dental" in res.json()["verticals"]


def test_full_call_flow_over_http(tmp_path: Path) -> None:
    client = _client(tmp_path)
    res = client.post(
        "/api/session", json={"vertical": "dental", "business_name": "Clínica Demo"}
    )
    assert res.status_code == 200
    session_id = res.json()["session_id"]
    assert "automático" in res.json()["reply"].lower()

    for text in ["pedir cita para limpieza", "me llamo Ana", "600123123"]:
        res = client.post("/api/message", json={"session_id": session_id, "text": text})
        assert res.status_code == 200
        assert res.json()["finished"] is False

    final = client.post("/api/message", json={"session_id": session_id, "text": "sí"})
    body = final.json()
    assert body["finished"] is True
    assert body["saved_call_id"] == 1

    calls = client.get("/api/calls").json()
    assert calls["count"] == 1
    assert calls["calls"][0]["name"] == "Ana"


def test_serves_frontend(tmp_path: Path) -> None:
    client = _client(tmp_path)
    index = client.get("/")
    assert index.status_code == 200
    assert "Recepción IA" in index.text
    assert client.get("/app.js").status_code == 200
    assert client.get("/styles.css").status_code == 200


def test_message_unknown_session_404(tmp_path: Path) -> None:
    client = _client(tmp_path)
    res = client.post("/api/message", json={"session_id": "nope", "text": "hola"})
    assert res.status_code == 404


def test_session_rejects_unknown_vertical(tmp_path: Path) -> None:
    client = _client(tmp_path)
    res = client.post(
        "/api/session", json={"vertical": "abogado", "business_name": "X"}
    )
    assert res.status_code == 422
