"""Contrato para el motor de generacion de lenguaje (LLM)."""
from typing import Protocol, Any
from app.domain.models import Intervention

class AIAdapter(Protocol):
    def adapt(
        self,
        intervention: Intervention,
        context: dict[str, Any]
    ) -> dict[str, Any]:
        """
        Genera el texto adaptado para una intervencion.
        Retorna un diccionario que DEBE cumplir con el esquema estricto.
        """
        ...
