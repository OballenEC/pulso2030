# TASKS.md

## Iteracion 0 (COMPLETADA)
- [x] Estructura, venv, git.
- [x] Modelos, motor de reglas, COM-B.
- [x] Catalogo, 7 reglas HTN, 8 fixtures.
- [x] 21 tests en verde.
- [x] Docs, CI, script.

## Iteracion 1: API + persistencia
- [ ] app/ports/repository.py, in_memory_repo.py
- [ ] Routers: profiles, assessments, assignments, dashboard, meta
- [ ] app/main.py FastAPI + Mangum
- [ ] Tests de contrato
- [ ] Decidir Cognito vs JWT

## Iteracion 2: IA
- [ ] app/ports/ai.py, template_ai.py
- [ ] bedrock_ai.py con fallback
- [ ] guardrails/output_validator.py + tests
- [ ] Verificar acceso Bedrock

## Iteracion 3: Cloud
- [ ] SAM template, DynamoDB, despliegue
- [ ] AWS Budgets con alarma

## Iteracion 4: Frontend
- [ ] React + TS + Tailwind
- [ ] Guion demo + video respaldo

## Bloqueado
- [ ] Validacion clinica (Gael)
- [ ] Requisitos hackathon
- [ ] Acceso Bedrock
