"""Tests de integracion para la API."""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

def test_flujo_completo():
    # 1. Crear Perfil
    payload = {
        "age": 48, "family_history": ["premature_cvd"],
        "physical_activity": "moderate", "diet_pattern": "fair",
        "tobacco": "never", "sleep_quality": "fair",
        "barriers": ["fear"], "last_systolic": 145, "last_diastolic": 92
    }
    res = client.post("/v1/profiles", json=payload)
    assert res.status_code == 200
    profile_id = res.json()["profile_id"]
    
    # 2. Evaluar (Motor de reglas)
    res = client.post("/v1/assessments", json={"profile_id": profile_id})
    assert res.status_code == 200
    data = res.json()
    assert data["engine_status"] == "ok"
    assert "HTN-RISK-001" in [t["rule_id"] for t in data["trace"] if t["fired"]]
    assessment_id = data["assessment_id"]
    
    # 3. Asignar (COM-B)
    res = client.post("/v1/assignments", json={"assessment_id": assessment_id, "barriers": ["fear"]})
    assert res.status_code == 200
    sel = res.json()
    assert sel["intervention_id"] == "EDU-BP-AWARENESS-01"
    assert sel["barrier_code"] == "fear"
