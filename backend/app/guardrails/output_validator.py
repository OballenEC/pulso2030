"""Validador estricto para las respuestas de IA."""
from typing import Any
from app.domain.models import Intervention

class GuardrailException(ValueError):
    """Se lanza cuando la IA viola una regla de seguridad."""
    pass

# Lista negra de terminos clinicos prohibidos (prevencion de diagnosticos)
FORBIDDEN_TERMS = ["diagnostico", "enfermedad", "medicamento", "dosis", "usted tiene"]

def validate_ai_output(output: Any, intervention: Intervention) -> dict[str, Any]:
    """
    Valida que la salida de la IA cumpla con el contrato y no alucine.
    """
    if not isinstance(output, dict):
        raise GuardrailException("La salida de la IA no es un diccionario.")

    # 1. Validar campos obligatorios
    required_fields = ["headline", "why_this_matters", "action_steps"]
    for field in required_fields:
        if field not in output:
            raise GuardrailException(f"Falta el campo obligatorio: {field}")

    # 2. Validar tipos
    if not isinstance(output["action_steps"], list):
        raise GuardrailException("action_steps debe ser una lista.")

    # Validar longitud
    if len(output["headline"]) > 80:
        raise GuardrailException("El titular excede 80 caracteres.")
    if len(output["why_this_matters"]) > 240:
        raise GuardrailException("La explicacion excede 240 caracteres.")
    if len(output["action_steps"]) > 3:
        raise GuardrailException("Demasiados pasos (max 3).")
    for step in output["action_steps"]:
        if len(step) > 120:
            raise GuardrailException("Un paso excede 120 caracteres.")

    # 3. Validar que el ID coincida (imposibilita que invente otra intervencion)
    if output.get("intervention_id") and output["intervention_id"] != intervention.id:
        raise GuardrailException("La IA intento cambiar el intervention_id.")
        
    # 4. Validar que no haya palabras prohibidas (lista negra)
    text_to_check = (
        output["headline"].lower() + " " +
        output["why_this_matters"].lower() + " " +
        " ".join(output["action_steps"]).lower()
    )
    for term in FORBIDDEN_TERMS:
        if term in text_to_check:
            raise GuardrailException(f"Se detecto un termino prohibido: {term}")

    return output
