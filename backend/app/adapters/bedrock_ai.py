"""Implementacion real de IA usando Amazon Bedrock (Claude 3)."""
import json
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from typing import Any
from app.domain.models import Intervention
from app.ports.ai import AIAdapter

class BedrockAI(AIAdapter):
    def __init__(self, region_name: str = "us-east-1"):
        self.client = boto3.client("bedrock-runtime", region_name=region_name)
        # ID del modelo Claude 3 Sonnet
        self.model_id = "anthropic.claude-3-sonnet-20240229-v1:0"

    def adapt(self, intervention: Intervention, context: dict[str, Any]) -> dict[str, Any]:
        # 1. Construccion del prompt blindado
        prompt = f"""
Eres un asistente de salud conductual. Reformula la siguiente intervencion preventiva.
No des diagnosticos ni prescribas medicamentos. Solo adapta el texto para hacerlo mas empatico y accionable.

Intervencion: {intervention.title}
Descripcion: {intervention.description}
Pasos base: {", ".join(intervention.steps)}
Barreras del usuario: {", ".join(context.get("barriers", []))}

Debes responder UNICAMENTE con un objeto JSON valido (sin markdown, sin texto extra) con esta estructura exacta:
{{
  "intervention_id": "{intervention.id}",
  "headline": "Titulo corto y motivador (max 80 chars)",
  "why_this_matters": "Explicacion empatica (max 240 chars)",
  "action_steps": ["Paso 1", "Paso 2", "Paso 3"],
  "implementation_intention": {"when": "esta semana", "where": "en tu entorno", "how": "paso a paso"}
}}
"""

        try:
            # 2. Llamada a Bedrock
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": 500,
                    "temperature": 0.2,
                    "messages": [{"role": "user", "content": prompt}]
                })
            )
            
            # 3. Parseo de la respuesta
            response_body = json.loads(response.get("body").read())
            content = response_body.get("content", [])[0].get("text", "").strip()
            
            # Limpieza por si el LLM añade bloques de markdown
            if content.startswith("```json"):
                content = content[7:-3]
            elif content.startswith("```"):
                content = content[3:-3]
                
            return json.loads(content.strip())

        except (BotoCoreError, ClientError) as e:
            # Error de red, credenciales o timeout de AWS
            raise RuntimeError(f"Bedrock no disponible: {e}")
        except json.JSONDecodeError:
            # El LLM alucino un JSON malformado
            raise RuntimeError("Bedrock devolvio un JSON invalido.")
