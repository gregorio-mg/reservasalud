# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)
- **Qué hice:** Inicialicé el repositorio `gregorio-mg/reservasalud` con la etiqueta `lab2-inicio`, activé la plantilla de PR y Dependabot (`.github/dependabot.yml`), configuré la protección de `main` mediante ruleset (`main protegida`), registré la declaración de uso de IA (`docs/lab2-ia.md`) y levanté la aplicación con Docker Compose (`PostgreSQL`, `Mailpit` y `citas-api` en `http://localhost:18000/docs`).
- **Qué medí:**
  - Versiones del entorno registradas en `E1` (Python 3.12, Docker 29.8.1, Compose v5.5.1, Make 4.4.1).
  - Bloqueo de push directo a `main` demostrado en `E2` y ruleset activo verificado en `E2b`.
  - Radiografía inicial: `53` hallazgos con `ruff check --select ALL src/` (`E3`), cadena de conexión con credenciales por defecto en `servicio_citas.py:33` (`E4`) y `python-multipart==0.0.17` en `requirements.txt` (`E5`).
  - Inspección del código heredado: detectada inyección SQL en `ServicioCitas.historial`, bug de solapamiento de citas en `ServicioCitas.reservar`, consulta N+1 y acoplamiento total a FastAPI, SQLAlchemy y `smtplib`.
- **Qué me bloqueó y cómo lo resolví:** Al intentar abrir `http://localhost:8000` vi que el servicio escuchaba en el puerto `18000` (`Makefile`) y que la raíz `/` devolvía `404`; accedí a `http://localhost:18000/docs`, probé `GET /salud` (`200 OK`) y guardé la captura `C1.png`.

## Sesión 2 (Partes D a F)
- **Qué hice:** Redacté el Plan de ACS en versión `0.1` (`docs/quality/PLAN-ACS.md`) con los requisitos de calidad medibles (`RC-1` a `RC-6`), marco normativo (RGPD, NIS2/CRA, ENS, AI Act), matriz RACI, Definition of Done, estrategia de pruebas, Quality Gates (`G0`–`G3`), línea base de métricas y tabla de riesgos. Documenté también el primer registro de decisión de arquitectura (`docs/adr/0001-estrategia-refactorizacion-y-gates.md`).

## Sesión 3 (Partes G y H)

## Sesión 4 (Partes I y J)
