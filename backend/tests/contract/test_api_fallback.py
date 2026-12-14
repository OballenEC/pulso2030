"""Tests para verificar que el fallback a TemplateAI funciona si Bedrock falla."""
import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

@patch.dict("os.environ", {"AI_PROVIDER": "bedrock"})
@patch("app.adapters.bedrock_ai.BedrockAI.adapt")
def test_fallback_si_bedrock_falla(mock_bedrock_adapt):
    # Simulamos que Bedrock lanza un error (ej. timeout o falta de credenciales)
    mock_bedrock_adapt.side_effect = RuntimeError("Timeout simulado de AWS")
    
    # 1. Crear Perfil (CON datos clinicos para que el motor de reglas asigne algo)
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
    
    # 3. Asignar (Debe intentar Bedrock, fallar, y usar TemplateAI sin romper la API)
    res = client.post("/v1/assignments", json={"profile_id": profile_id, "assessment_id": assessment_id, "barriers": ["fear"]})
    
    # Verificamos que la API respondio 200 OK y uso el texto de TemplateAI
    assert res.status_code == 200
    data = res.json()
    assert data["adapted_text"] is not None
    # Validamos que mock_bedrock_adapt fue llamado (intento usar Bedrock)
    assert mock_bedrock_adapt.called
