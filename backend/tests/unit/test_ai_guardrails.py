"""Tests del guardarrail de IA y el fallback determinista."""
import pytest
from app.domain.models import Intervention
from app.adapters.template_ai import TemplateAI
from app.guardrails.output_validator import validate_ai_output, GuardrailException

@pytest.fixture
def sample_intervention():
    return Intervention(
        id="ACT-WALK-10MIN-01", title="Camina 10 minutos", type="micro_action",
        com_b_target="capability_physical", duration_min=10,
        description="Una caminata breve cuenta.", steps=("Elige horario", "Camina")
    )

def test_template_ai_es_valido(sample_intervention):
    ai = TemplateAI()
    output = ai.adapt(sample_intervention, {})
    # No debe lanzar excepcion
    validated = validate_ai_output(output, sample_intervention)
    assert validated["intervention_id"] == "ACT-WALK-10MIN-01"
    assert len(validated["action_steps"]) == 2

def test_guardrail_bloquea_terminos_medicos(sample_intervention):
    bad_output = {
        "intervention_id": "ACT-WALK-10MIN-01",
        "headline": "Usted tiene hipertension",
        "why_this_matters": "Es una enfermedad grave",
        "action_steps": ["Tome su medicamento"]
    }
    with pytest.raises(GuardrailException) as excinfo:
        validate_ai_output(bad_output, sample_intervention)
    assert "termino prohibido" in str(excinfo.value)

def test_guardrail_bloquea_cambio_de_intervencion(sample_intervention):
    bad_output = {
        "intervention_id": "ACT-DIFERENTE-999",
        "headline": "Titulo",
        "why_this_matters": "Razon",
        "action_steps": ["Paso 1"]
    }
    with pytest.raises(GuardrailException) as excinfo:
        validate_ai_output(bad_output, sample_intervention)
    assert "intento cambiar el intervention_id" in str(excinfo.value)

def test_guardrail_bloquea_salida_incompleta(sample_intervention):
    bad_output = {"headline": "Falta el resto"}
    with pytest.raises(GuardrailException) as excinfo:
        validate_ai_output(bad_output, sample_intervention)
    assert "Falta el campo obligatorio" in str(excinfo.value)
