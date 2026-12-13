He leído la política de uso de IA de la asignatura.

# Declaración de uso de IA · Lab 2 · E036

No he usado IA.

<!--
Si usáis IA: borrad la línea «No he usado IA.» y copiad el bloque de abajo una vez por cada uso,
numerando las entradas (## Entrada 1, ## Entrada 2…). La entrada de ejemplo sin tocar no cuenta.
Los siete campos son obligatorios; si fue solo como tutor o para la ortografía, escribid
«no aplica» en «Código recibido» y en «Evidencia de ejecución».

## Entrada N

- **Herramienta:**
- **Prompt (literal, copiado tal cual):**
- **Código recibido (el fragmento, o la ruta del archivo donde está):**
- **Dónde lo usé (parte, archivo o pregunta):**
- **Propósito (para qué lo necesitaba):**
- **Qué hace (con mis palabras; línea a línea si es corto):**
- **Evidencia de ejecución:**
-->

## Entrada 1 · Redacción de Plan de ACS v0.1, ADR-0001 y bitácora (Partes C y D)
- **Herramienta y modelo:** Gemini (asistente de chat).
- **Qué pedí:** Estructurar el Plan de ACS v0.1 (`docs/quality/PLAN-ACS.md`) con requisitos medibles `RC-1..RC-6` y gates `G0..G3`, y redactar el `ADR-0001` a partir de las métricas medidas en `E3`, `E4` y `E5`.
- **Qué acepté, qué descarté y qué modifiqué:** Revisé y ajusté las métricas de línea base (53 hallazgos de Ruff, línea exacta de `servicio_citas.py:33` y versión `python-multipart==0.0.17`) y los roles del repositorio (`gregorio-mg` y `gmg331`) para que coincidieran exactamente con mis evidencias reales.

## Entrada 2 · Suite de caracterización, refactorización hexagonal y gates CI (Partes E, G, H e I)
- **Herramienta y modelo:** Gemini (asistente de chat).
- **Qué pedí:** Diseñar casos de prueba de caracterización con EP y BVA, guiar la separación de `ServicioCitas` en `dominio`, `aplicacion`, `adaptadores` y `api` con dobles de prueba, y configurar contratos `import-linter`, reglas Semgrep y `ADR-0002`/`ADR-0003`.
- **Qué acepté, qué descarté y qué modifiqué:** Verifiqué manualmente que cada ruta HTTP mantuviera exactamente los códigos de estado (201, 204, 404, 409, 422) y mensajes de error esperados por las pruebas de caracterización, y ajusté `sonar-project.properties` y `CODEOWNERS` con mis identificadores reales (`gregorio-mg`, `gregorio-mg_reservasalud` y `gmg331`).
