# PULSO 2030

**Tu futuro comienza antes de los sintomas.**

Plataforma de prevencion sanitaria adaptativa. Hackathon Codigo Facilito.

## Arquitectura y Diferenciador
PULSO 2030 no es un chatbot medico. Es una tuberia determinista de 3 capas:
1. **Capa Clinica:** Motor de reglas determinista (YAML) que evalua el riesgo y define un *allowlist* de acciones seguras.
2. **Capa Conductual (COM-B):** Selecciona **UNA** sola accion del allowlist basandose en las barreras del usuario (ej. falta de tiempo, miedo).
3. **Capa Generativa (IA):** Redacta la accion elegida para hacerla empatica. Pasa por un **Guardarrail** que bloquea diagnosticos, medicamentos o cambios en la intervencion. Si la IA falla, el sistema usa un *fallback* (TemplateAI).

## Requisitos
- Python 3.12+
- Node.js (Opcional, el frontend actual no lo requiere)

## Como ejecutar el proyecto (Paso a Paso)

### 1. Levantar el Backend (API + IA)
Abre una terminal en la raiz del proyecto:
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
$env:PYTHONPATH = "."
uvicorn app.main:app --reload
```
*La API estara disponible en http://127.0.0.1:8000/docs*

### 2. Levantar el Frontend
Abre una **segunda terminal** en la raiz del proyecto:
```powershell
cd frontend
python -m http.server 5173
```
*Abre tu navegador en http://localhost:5173*

## Pruebas
El backend cuenta con 28 tests (unitarios y de integracion):
```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m pytest
```

## Documentacion
- `docs/ARCHITECTURE.md`: Detalles tecnicos.
- `docs/CLINICAL_RULES.md`: Estado de validacion de reglas.
- `docs/SECURITY.md`: Guardarrailes y privacidad.
- `docs/DECISIONS.md`: Registro de decisiones (ADRs).
