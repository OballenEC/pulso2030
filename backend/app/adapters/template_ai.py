"""Implementacion de IA basada en plantillas deterministas."""
from typing import Any
from app.domain.models import Intervention
from app.ports.ai import AIAdapter

class TemplateAI(AIAdapter):
    """
    Genera el texto usando los datos predefinidos en el catalogo.
    Nunca llama a un LLM, por lo que es 100% seguro y rapido.
    """
    def adapt(self, intervention: Intervention, context: dict[str, Any]) -> dict[str, Any]:
        return {
            "intervention_id": intervention.id,
            "headline": intervention.title,
            "why_this_matters": intervention.description,
            "action_steps": list(intervention.steps),
            "implementation_intention": {
                "when": "esta semana",
                "where": "en tu entorno",
                "how": "siguiendo los pasos"
            }
        }
