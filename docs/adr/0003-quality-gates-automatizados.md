# ADR-0003: Implantación de Quality Gates automatizados (G0–G3) y análisis SAST/SCA/SonarCloud

- **Estado:** aceptada
- **Fecha:** 2026-12-13
- **Decisores:** Equipo de Calidad y Arquitectura de ReservaSalud

## Contexto
Tras refactorizar `citas-api` en capas (`ADR-0002`), es necesario evitar regresiones en estilo, secretos, contratos de arquitectura, inyección SQL o dependencias vulnerables (como `python-multipart==0.0.17`, detectada en E5). Confiar en revisiones manuales exclusivas es propenso a errores humanos.

## Opciones consideradas
1. **Ejecución manual de linters y pruebas antes de abrir PR:** Depende de la disciplina individual y no deja rastro auditado ni bloquea merges defectuosos.
2. **Quality Gates en tres niveles (`G0` pre-commit local, `G1`/`G2` en GitHub Actions con Ruff, pytest, import-linter, Semgrep, Trivy y SonarCloud, y `G3` con `CODEOWNERS` y ruleset):** Automatiza la verificación objetiva en cada commit y PR, bloqueando cualquier incumplimiento antes de entrar en `main`.
3. **Solo análisis en SonarCloud sin reglas locales ni SAST/SCA específicos:** No detecta vulnerabilidades de dependencias (`requirements.txt`) ni reglas específicas de SQL en `sqlalchemy.text()`.

## Decisión
Elegimos la **opción 2**: configurar `.pre-commit-config.yaml` (`G0`), el workflow `.github/workflows/calidad.yml` (`G1` y `G2` con Semgrep propio `.semgrep/reglas-reservasalud.yml`, Trivy sobre `requirements.txt` y SonarQube Cloud) y `.github/CODEOWNERS` (`G3` exigiendo aprobación de `@gregorio-mg` o `@gmg331` distinta al autor).

## Consecuencias
- **Positivas:** Ningún cambio entra en `main` sin pasar estilo, arquitectura, pruebas con cobertura $\ge 80\%$, SAST, SCA, Quality Gate de SonarCloud y revisión por pares.
- **Negativas (lo que aceptamos pagar):** Necesidad de mantener actualizados los hashes SHA de hooks y acciones de GitHub, y dependencia de la disponibilidad de SonarCloud en los PR.
- **Cómo sabremos si nos equivocamos (indicador y umbral):** Si aparecen falsos positivos recurrentes en Semgrep que obliguen a saltar gates o si los PR quedan bloqueados por fallos de configuración del pipeline.
