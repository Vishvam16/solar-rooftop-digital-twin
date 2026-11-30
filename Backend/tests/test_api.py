"""API tests. Run with the reference engine (no PySD needed):  SOLAR_ENGINE=reference pytest
or without the variable to test the real PySD path."""
from fastapi.testclient import TestClient
from app.main import app

c = TestClient(app)


def test_model_and_baseline():
    m = c.get("/api/model").json()
    assert {l["key"] for l in m["levers"]} >= {"s", "CN", "CW"}
    r = c.post("/api/simulate", json={"params": {}}).json()
    assert len(r["series"]["time"]) == 121


def test_parameter_change_changes_results():
    a = c.post("/api/simulate", json={"params": {}}).json()["kpis"]
    b = c.post("/api/simulate", json={"params": {"s": 0.6}}).json()["kpis"]
    assert b["adoption_percent"] != a["adoption_percent"]


def test_invalid_input_is_rejected_not_crashing():
    assert c.post("/api/simulate", json={"params": {"s": 5}}).status_code == 422
    assert c.post("/api/simulate", json={"params": {"bogus": 1}}).status_code == 422
    assert c.post("/api/simulate", json={"params": {"s": "abc"}}).status_code == 422
    assert c.post("/api/simulate", json={"params": {}}).status_code == 200


def test_presets_and_sensitivity():
    p = c.post("/api/scenarios/presets").json()
    assert [s["id"] for s in p["scenarios"]] == ["baseline", "high_subsidy", "infrastructure", "combined"]
    s = c.post("/api/sensitivity", json={"params": {}, "parameters": ["s", "CN"], "delta_pct": 20}).json()
    assert len(s["rows"]) == 2
