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
- **Qué hice:** Redacté el Plan de ACS en versión `0.1` (`docs/quality/PLAN-ACS.md`) con los requisitos de calidad medibles (`RC-1` a `RC-6`), marco normativo (RGPD, NIS2/CRA, ENS, AI Act), matriz RACI, Definition of Done, estrategia de pruebas, Quality Gates (`G0`–`G3`), línea base de métricas y tabla de riesgos. Documenté el `ADR-0001` y desarrollé una suite de caracterización con particiones de equivalencia (EP) y valores frontera (BVA) en `tests/caracterizacion/test_caracterizacion_api.py`.
- **Qué medí:** `24` pruebas de caracterización en verde (`E6`) alcanzando un `92%` de cobertura sobre el código heredado (`E7`).

## Sesión 3 (Partes G y H)
- **Qué hice:** Refactoricé `citas-api` eliminando `src/citas_api/servicio_citas.py` y separando el sistema en 4 capas (`dominio`, `aplicacion`, `adaptadores` y `api`). Parametrizé todas las consultas SQL, corregí el solapamiento parcial de franjas horarias en `agenda.py`, creé dobles en memoria (`tests/unit/dobles.py`) y pruebas unitarias (`tests/unit/test_gestor_citas.py`), configuré contratos en `pyproject.toml` con `import-linter` y documenté el `ADR-0002`.
- **Qué medí:** `28` pruebas en verde (24 de caracterización + 4 unitarias) con un `99%` de cobertura global y `100%` en `dominio`, `aplicacion` y `api` (`E8`), y `3` contratos de arquitectura cumplidos con `0` rotos (`E9`).

## Sesión 4 (Partes I y J)
- **Qué hice:** Activé el gate local `G0` con `.pre-commit-config.yaml` (`ruff`, `gitleaks`, `import-linter`), configuré SonarQube Cloud (`sonar-project.properties`), definí reglas SAST propias en `.semgrep/reglas-reservasalud.yml`, activé el pipeline `.github/workflows/calidad.yml` (`G1` y `G2`), eliminé la dependencia vulnerable `python-multipart==0.0.17` recompilando `requirements.txt`, configuré `.github/CODEOWNERS` (`@gregorio-mg` y `@gmg331`) y documenté el `ADR-0003`.
- **Qué medí:** Todos los hooks de `pre-commit` en verde (`E10`) y `requirements.txt` limpio sin `python-multipart` (`E11`).
- **Qué me bloqueó y cómo lo resolví:** Al ejecutar `pre-commit` sin el entorno virtual activado falló el hook local `lint-imports` por no encontrar el binario en el `PATH`; activé `.venv` (`source .venv/bin/activate`) y corregí una línea de 108 caracteres en `infraestructura.py`, pasando todos los hooks con código `0`.
- **Cierre (Parte J):** Fusionado el PR #10 con los 4 checks de GitHub Actions (`G1` y `G2`) y la aprobación de `CODEOWNERS` (`@gmg331`, `G3`). Añadidos los 4 status checks obligatorios al ruleset `main protegida` (`E14`), actualizado el Plan de ACS a versión `v1.0` con las cifras medidas tras la refactorización y verificadas las 15 evidencias con `scripts/verificar_lab2.sh` (`32 OK · 0 FALTA` en `E15`).
