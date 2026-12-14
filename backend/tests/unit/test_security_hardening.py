import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_status_validation():
    res = client.patch("/v1/assignments/dummy-id", json={"status": "completed_by_hacker"})
    # Pydantic Literal debe rechazar con 422 Unprocessable Entity
    assert res.status_code == 422

def test_profile_assessment_integrity():
    # 1. Crear Perfil A
    res_a = client.post("/v1/profiles", json={"age": 40})
    profile_a = res_a.json()["profile_id"]
    
    # 2. Crear Perfil B
    res_b = client.post("/v1/profiles", json={"age": 50})
    profile_b = res_b.json()["profile_id"]
    
    # 3. Evaluar Perfil A
    res_eval = client.post("/v1/assessments", json={"profile_id": profile_a})
    assessment_a = res_eval.json()["assessment_id"]
    
    # 4. Intentar asignar Assessment de A al Perfil B (Debe fallar con 403)
    res_asg = client.post("/v1/assignments", json={
        "profile_id": profile_b,
        "assessment_id": assessment_a,
        "barriers": ["fear"]
    })
    assert res_asg.status_code == 403
