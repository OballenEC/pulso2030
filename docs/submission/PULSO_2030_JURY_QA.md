# Preparación para Preguntas del Jurado

**1. ¿Qué problema social específico resuelve PULSO?**
Reduce la brecha de adherencia a la prevención. Ayuda a personas con barreras cognitivas o de alfabetización en salud a comprender y completar una acción preventiva.

**2. ¿Qué aporta realmente la inteligencia artificial?**
La IA (Amazon Bedrock con fallback local) NO toma decisiones clínicas. Solo adapta el lenguaje para hacerlo más empático y comprensible.

**3. ¿Cómo evitan que la IA proporcione recomendaciones clínicas incorrectas?**
La IA solo recibe la intervención que el motor determinista (reglas YAML) ya seleccionó. Además, hay un guardarraíl que bloquea términos prohibidos como "diagnóstico" o "medicamento".

**4. ¿Qué está conectado realmente a AWS?**
El backend corre localmente (FastAPI). PULSO CONNECT y REMINDERS son simuladores locales (HTML/JS). La arquitectura de AWS (Lambda, IoT Core, SNS, EventBridge) está propuesta y diseñada para su futuro despliegue.

**5. ¿Cómo atienden a personas con distintas capacidades?**
Usamos tipografía grande (18px), botones de 48px, alto contraste y una función de lectura en voz alta (Text-to-Speech) que permite escuchar el plan preventivo.

**6. ¿Qué falta para desplegar el sistema de manera real?**
Integrar el repositorio en DynamoDB, autenticar con Amazon Cognito y validar las reglas clínicas con profesionales médicos (como el equipo de enfermería de la UNAM).