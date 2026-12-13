"""Tests de integracion para la API."""
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_flujo_completo_y_dashboard():
    # 1. Crear Perfil
    payload = {
        "age": 48, "family_history": ["premature_cvd"],
        "physical_activity": "moderate", "diet_pattern": "fair",
        "tobacco": "never", "sleep_quality": "fair",
        "barriers": ["fear"], "last_systolic": 145, "last_diastolic": 92
    }
    res = client.post("/v1/profiles", json=payload)
    profile_id = res.json()["profile_id"]
    
    # 2. Evaluar
    res = client.post("/v1/assessments", json={"profile_id": profile_id})
    assessment_id = res.json()["assessment_id"]
    
    # 3. Asignar
    res = client.post("/v1/assignments", json={"profile_id": profile_id, "assessment_id": assessment_id, "barriers": ["fear"]})
    assert res.status_code == 200
    assignment_id = res.json()["assignment_id"]
    assert res.json()["status"] == "pending"
    
    # 4. Ver Dashboard (0% completado)
    res = client.get(f"/v1/dashboard/{profile_id}")
    assert res.status_code == 200
    dash = res.json()
    assert len(dash["pending_actions"]) == 1
    assert dash["gap_closure_rate"] == 0.0
    
    # 5. Completar la asignacion
    res = client.patch(f"/v1/assignments/{assignment_id}", json={"status": "completed"})
    assert res.status_code == 200
    assert res.json()["status"] == "completed"
    
    # 6. Ver Dashboard (100% completado)
    res = client.get(f"/v1/dashboard/{profile_id}")
    dash = res.json()
    assert len(dash["pending_actions"]) == 0
    assert len(dash["completed_actions"]) == 1
    assert dash["gap_closure_rate"] == 1.0
