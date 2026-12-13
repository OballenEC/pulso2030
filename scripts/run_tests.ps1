# PULSO 2030 - Ejecuta tests del backend
param([switch]$Coverage)
$ErrorActionPreference = "Stop"
$backend = Join-Path $PSScriptRoot "..\backend"
Push-Location $backend
try {
    $py = Join-Path $backend ".venv\Scripts\python.exe"
    if (-not (Test-Path $py)) { $py = "python" }
    & $py -m pip install -e ".[dev]" --quiet
    if ($Coverage) {
        & $py -m pytest --cov=app.domain --cov-report=term-missing
    } else {
        & $py -m pytest
    }
} finally { Pop-Location }
