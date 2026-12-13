# ARCHITECTURE.md

## Capas
- app/domain/  Dominio puro. Cero I/O.
- app/ports/   Contratos (Protocols).
- app/adapters/ Implementaciones concretas.
- app/guardrails/ Validacion de salida IA.
- app/api/     Routers FastAPI (Iteracion 1).

## Regla de dependencia
El dominio NO importa boto3, fastapi, requests, botocore, starlette.
Verificado por test AST.

## Flujo
1. Profile.facts() -> dict
2. evaluate(rules, facts) -> AssessmentResult
3. select_intervention(...) -> una intervencion
4. (Iteracion 2) AIAdapter.adapt(...) -> redacta SOLO esa intervencion

## Determinismo
100 ejecuciones -> misma salida. Verificado por test.
