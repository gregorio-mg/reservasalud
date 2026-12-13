# ADR-0001: Estrategia de caracterización previa y Quality Gates progresivos

- **Estado:** aceptada
- **Fecha:** 2026-12-13
- **Decisores:** Equipo de Calidad y Arquitectura de ReservaSalud

## Contexto
La versión inicial (`0.9.0`) de `citas-api` concentra toda la lógica en `ServicioCitas` (`src/citas_api/servicio_citas.py`): validación de entrada, reglas de negocio, consultas SQL (incluyendo una concatenación vulnerable en `historial`), envío SMTP y excepciones HTTP de FastAPI. Además, el análisis inicial muestra 53 hallazgos de `ruff --select ALL` (evidencia E3), credenciales por defecto en el código (E4), una dependencia vulnerable (`python-multipart==0.0.17`, E5) y una única prueba automatizada. Refactorizar directamente sin red de seguridad conlleva un alto riesgo de romper contratos observables de la API.

## Opciones consideradas
1. **Reescritura completa desde cero sin pruebas previas:** Rápida al inicio, pero con alto riesgo de introducir regresiones silenciosas en validaciones, códigos HTTP y formato de notificaciones SMS.
2. **Caracterización del comportamiento actual + refactorización incremental por capas con Quality Gates:** Fijar primero la conducta observable mediante pruebas de caracterización (EP/BVA), extraer después dominio, aplicación, adaptadores y API verificando contratos con `import-linter`, y blindar `main` con gates automatizados (pre-commit, CI, Semgrep, SonarCloud y revisión obligatoria).
3. **No hacer nada y mantener el monolito heredado:** Inaceptable por deuda técnica, acoplamiento y vulnerabilidades de seguridad.

## Decisión
Elegimos la **opción 2**: construir primero una suite de pruebas de caracterización sobre la API heredada antes de modificar su estructura interna, migrar progresivamente hacia una arquitectura en capas (`dominio`, `aplicacion`, `adaptadores`, `api`) respaldada por pruebas unitarias con dobles, y exigir Quality Gates automatizados (`G0` a `G3`) en cada Pull Request.

## Consecuencias
- **Positivas:** Seguridad frente a regresiones durante la refactorización; ejecución rápida de pruebas unitarias sin infraestructura; cumplimiento verificable de fronteras arquitectónicas y de seguridad en cada PR.
- **Negativas (lo que aceptamos pagar):** Mayor inversión inicial en pruebas de caracterización y configuración de pipelines antes de entregar nuevas funcionalidades.
- **Cómo sabremos si nos equivocamos (indicador y umbral):** Si el tiempo de ejecución del pipeline de PR (`G2`) supera los 5 minutos de forma habitual o si se producen regresiones en endpoints tras fusionar PRs con los gates en verde.
