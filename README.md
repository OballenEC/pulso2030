# PULSO 2030

**Tu futuro comienza antes de los sintomas.**

Plataforma de prevencion sanitaria adaptativa. Iteracion 0: nucleo determinista.

## Que existe hoy

- Motor de reglas determinista y versionado.
- Emparejamiento barrera -> intervencion (COM-B).
- Catalogo de 10 intervenciones.
- 7 reglas iniciales para hipertension.
- 8 perfiles sinteticos.
- 21 tests en verde.

**NO existe todavia:** API, frontend, AWS, IA. Eso es Iteracion 1-4.

## Instalacion

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest
```

O desde la raiz: `.\scripts\run_tests.ps1`

## Principios

1. El dominio no importa boto3, fastapi, requests ni botocore. Verificado por test.
2. Misma entrada -> misma salida. Verificado con 100 ejecuciones.
3. Reglas clinicas en Git, no en base de datos.
4. Datos sinteticos exclusivamente en el MVP.
