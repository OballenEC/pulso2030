# PULSO 2030 — Submission Package
## Hackathon AWS × Código Facilito | Reto 3: Impacto Social

### A. Identificación
- **Nombre:** PULSO 2030
- **Lema:** Tu futuro comienza antes de los síntomas.
- **Reto:** 3 — Impacto Social.
- **Descripción:** Plataforma de prevención accesible que traduce información clínica compleja en micro-acciones preventivas comprensibles, guiando al usuario desde la evaluación hasta la acción y el seguimiento.

### B. Problema Social
Existe una brecha crítica entre recibir una recomendación médica y ejecutarla. Las personas con barreras cognitivas, visuales o de alfabetización en salud no solo necesitan información; necesitan que se les guíe paso a paso. La prevención actual es genérica y abrumadora, lo que resulta en falta de adherencia.

### C. Solución
PULSO 2030 acompaña al usuario mediante un flujo accesible:
1. Completa un perfil sintético.
2. Un motor determinista evalúa las reglas clínicas.
3. Se selecciona **una sola** micro-acción (COM-B) adaptada a su barrera.
4. El usuario puede **escuchar su plan** (Text-to-Speech) si tiene barreras visuales.
5. Registra su cumplimiento y observa su progreso en el Dashboard.

### D. Propuesta de Valor
No es otro dashboard médico. Es un **motor de intervención conductual**. La IA no diagnostica ni receta; el motor determinista (YAML) toma la decisión clínica y la IA solo redacta el mensaje para hacerlo empático.

### E. Arquitectura Técnica
- **Backend:** FastAPI (Python).
- **Dominio:** Motor determinista con reglas YAML + Modelo COM-B.
- **IA:** Amazon Bedrock (Claude 3) con *Fallback* local (`TemplateAI`) si falla la red.
- **Frontend:** HTML, CSS y Vanilla JavaScript (Accesible, sin dependencias externas).
- **Seguridad:** 30 pruebas unitarias y de integración en verde.

### F. AWS: Implementación frente a Propuesta
| Servicio | Estado Real | Descripción |
| :--- | :--- | :--- |
| **Amazon Bedrock** | Implementado (con Fallback) | Usado para redactar el plan. Si falla, el sistema usa plantillas locales. |
| **AWS IoT Core** | Simulación local | PULSO CONNECT demuestra el flujo BLE -> Gateway -> Cloud. |
| **AWS Lambda** | Simulación local | Arquitectura propuesta para desplegar el backend FastAPI. |
| **EventBridge / SNS** | Simulación local | PULSO REMINDERS demuestra cómo se agendarían notificaciones. |
| **DynamoDB** | No implementado | El MVP usa base de datos en memoria. |

### G. Instalación en 3 Pasos (Local)
1. Clonar: `git clone https://github.com/OballenEC/pulso2030.git`
2. Backend (Terminal 1):
   ```bash
   cd backend && python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -e ".[dev]"
   $env:PYTHONPATH="."
   uvicorn app.main:app --reload
   ```
3. Frontend (Terminal 2):
   ```bash
   cd frontend && python -m http.server 5173
   ```
   *Abrir en navegador: `http://localhost:5173`*

### H. Demostración
- **Video de demostración:** [PENDIENTE DE AGREGAR ENLACE]
- **Duración:** 3 minutos (Recorrido: Evaluación -> TTS -> Completar acción -> Acordeón AWS).
- **Nota:** Todos los datos usados en la demo son sintéticos.

### I. Evidencias
Revisar la carpeta `/evidence` para ver capturas de pantalla, resultados de pruebas y presentación.

### J. Impacto Social y Viabilidad
- **Beneficiarios:** Pacientes con barreras de comprensión o adultos mayores.
- **Barreras reducidas:** Cognitivas (al recibir 1 sola acción), visuales (Text-to-Speech), tecnológicas (interfaz simple).
- **Viabilidad:** El MVP demuestra que la arquitectura es funcional y escalable a la nube con AWS Lambda.

### K. Limitaciones Conocidas
- No es un dispositivo médico ni emite diagnósticos.
- Las reglas YAML no cuentan con validación de un comité clínico oficial (aún).
- No hay persistencia real (DynamoDB) ni autenticación (Cognito) en esta fase MVP.
- El hardware físico (tensiómetro BLE) no está conectado; se simula en la interfaz.

### L. Equipo
Desarrollado por Ballen (Full Stack / Arquitecto) y ChatGPT/DeepSeek (Asistentes de IA).
