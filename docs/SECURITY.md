# SECURITY.md

## Datos
- MVP: datos sinteticos exclusivamente.
- Sin texto libre del usuario al LLM.

## Implementado (Iteracion 0)
- Validacion de esquema en carga de reglas.
- Aislamiento de dominio verificado por AST.
- Traza auditable por regla.

## Planificado (Iteraciones 1-3)
- Cognito/JWT, rate limiting, TLS, cifrado en reposo.
- Secrets Manager.
- Guardarrail de salida (schema + allowlist).
- Logs sin PII.

## Regulatorio (Mexico)
- COFEPRIS: no diagnosticar/dosificar/predecir.
- LFPDPPP: neutralizado por datos sinteticos.
- NOM-004/024: no aplica (sin expediente).
- Sin claims de eficacia.
