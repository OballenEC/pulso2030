# DECISIONS.md - ADR

## ADR-001: Reglas clinicas en Git
Versionadas en backend/data/rules/v{n}/*.yaml. Trazabilidad = git log.

## ADR-002: Edad entera en MVP
Datos sinteticos -> riesgo bajo. Produccion: migrar a rango + cifrado.

## ADR-003: IA reemplazable (puerto/adaptador)
TemplateAI fallback si Bedrock falla.

## ADR-004: Seleccion restringida
LLM nunca ve catalogo completo. Solo recibe intervention_id elegido.

## ADR-005: COM-B como marco conductual
Michie et al. (2011). Marco publicado y citable.
