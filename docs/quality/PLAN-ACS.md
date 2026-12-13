# Plan de ACS · ReservaSalud · v0.1

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | 2026-11-26 | Equipo base | Plantilla vacía |
| 0.1 | 2026-12-13 | E036 | Versión inicial Lab 2: contexto, RC-1..RC-6, normativa, roles, DoD, estrategia de pruebas, gates G0–G3, seguridad, línea base y riesgos |

## 1. Propósito, alcance y contexto · Lab 2
Este Plan de Aseguramiento de la Calidad del Software (ACS) establece los estándares, controles y puertas de calidad (*Quality Gates*) para **`citas-api`**, el servicio central de reserva, consulta y cancelación de citas médicas de la plataforma SaaS **ReservaSalud**.

- **Usuarios:** Pacientes (vía canales cliente y notificaciones SMS), personal administrativo de clínicas privadas y equipo de desarrollo/operaciones.
- **Características críticas (ISO/IEC 25010):**
  1. **Seguridad:** Protección de datos personales y de salud frente a inyección SQL, exposición de credenciales y dependencias vulnerables.
  2. **Fiabilidad (Integridad y Disponibilidad):** Ausencia de solapamientos de citas en un mismo profesional y consistencia transaccional.
  3. **Mantenibilidad (Modularidad y Analizabilidad):** Desacoplamiento entre dominio, casos de uso, infraestructura y transporte HTTP.
  4. **Adecuación funcional:** Cumplimiento estricto de horarios clínicos, duraciones por especialidad y política de antelación en cancelaciones.

### Requisitos de calidad medibles (RC)
- **RC-1 (Seguridad en código):** `0` vulnerabilidades críticas o altas detectadas por SAST (Semgrep / SonarQube) y `0` consultas SQL construidas mediante interpolación de cadenas.
- **RC-2 (Cadena de suministro):** `0` dependencias con vulnerabilidades conocidas de severidad alta o crítica en `requirements.txt` (actualización en `< 48 h` para críticas y `< 7 d` para altas).
- **RC-3 (Secretos):** `0` credenciales, tokens o contraseñas en claro en el código fuente o historial reciente (verificado en pre-commit y CI).
- **RC-4 (Cobertura y pruebas):** Cobertura de líneas $\ge 80\%$ en `src/citas_api` y $100\%$ de las pruebas de caracterización y unitarias en verde antes de fusionar a `main`.
- **RC-5 (Complejidad y estilo):** `0` errores de linter/formato (`ruff check` y `ruff format --check`) y complejidad ciclomática por función $\le 10$.
- **RC-6 (Arquitectura):** `0` violaciones de dependencia entre capas (`dominio` independiente de `adaptadores`, `api` y frameworks externos, verificado con `import-linter`).

## 2. Marco normativo · Lab 2
- **RGPD (Reglamento (UE) 2016/679):** Los registros de citas médicas vinculan identidad/teléfono con especialidades clínicas (datos relativos a la salud, art. 9). Exige minimización de datos, confidencialidad, control de acceso y prevención de fugas (como inyección SQL o logs con PII).
- **Directiva NIS2 (UE 2022/2555) y CRA (Cyber Resilience Act):** El sector sanitario es entidad esencial bajo NIS2, obligando a gestionar riesgos de ciberseguridad, vulnerabilidades en la cadena de suministro (SBOM/Dependabot) y notificación de incidentes.
- **ENS (Esquema Nacional de Seguridad, RD 311/2022):** Aplicable como marco de referencia si ReservaSalud presta servicio a centros concertados con el Sistema Nacional de Salud.
- **AI Act (Reglamento (UE) 2024/1689):** Si se incorpora un módulo futuro de optimización/recomendación de huecos mediante IA, deberá clasificarse según su nivel de riesgo, garantizando trazabilidad, supervisión humana y ausencia de sesgos discriminatorios en el acceso asistencial.

## 3. Organización y roles · Lab 2
- **Autor del cambio (Desarrollador · `gregorio-mg`):** Implementa cambios en ramas de trabajo, ejecuta controles locales (`G0`/`G1`) y documenta evidencias y decisiones (ADR).
- **Revisor de código y calidad (`gmg331` / `CODEOWNERS`):** Verifica cumplimiento de estándares, pruebas y arquitectura antes de aprobar cualquier Pull Request (`G3`).
- **Propietario del repositorio / Arquitectura:** Aprueba cambios en `.github/`, `docs/quality/`, `docs/adr/` y reglas de protección de rama (`main`).

| Actividad | Autor (`gregorio-mg`) | Revisor (`gmg331`) | CI Automatizado |
|---|---|---|---|
| Desarrollo y pruebas locales | R / A | I | — |
| Ejecución de gates de PR (`G2`) | C | I | R / A |
| Revisión y aprobación de PR (`G3`) | C | R / A | — |
| Actualización de Plan ACS y ADR | R | A | I |

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error) · Lab 5
*(Se completará en el Lab 5 con métricas de producción).*

## 5. Estándares y Definition of Done · Lab 2
Un Pull Request hacia `main` solo se considera terminado (*Done*) cuando cumple:
1. Código formateado y sin advertencias bajo las reglas de `ruff` definidas en `pyproject.toml`.
2. Todas las pruebas existentes (caracterización y unitarias) pasan sin errores y las nuevas funcionalidades incluyen sus pruebas.
3. Sin secretos hardcodeados ni vulnerabilidades introducidas (SAST y SCA limpios).
4. Contratos de arquitectura (`lint-imports`) respetados.
5. Documentación actualizada (ADR si hay decisión estructural, bitácora y declaración de IA si procede).
6. Pipeline de CI en verde y aprobación explícita de al menos 1 revisor en GitHub.

## 6. Estrategia de pruebas · Lab 2 (inicio) y Lab 3
- **Pruebas de caracterización (`tests/caracterizacion/`):** Fijan el comportamiento observable actual de la API heredada mediante particiones de equivalencia (EP) y análisis de valores frontera (BVA) contra PostgreSQL y Mailpit reales antes de refactorizar.
- **Pruebas unitarias (`tests/unit/`):** Validan la lógica de dominio y casos de uso de forma aislada y determinista mediante dobles de prueba (repositorio en memoria, reloj fijo, pasarela SMS falsa), sin requerir Docker.
- **Cobertura objetivo:** $\ge 80\%$ global en `src/citas_api` y $\ge 90\%$ en la capa `dominio`.

## 7. Quality Gates · Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)
| Gate | Momento | Criterio y umbral | Acción | Responsable | Evidencia |
|---|---|---|---|---|---|
| **G0** | Pre-commit (local) | Formato `ruff`, detección de secretos (`gitleaks`/hooks) y archivos grandes bloqueados | Hard (bloquea commit) | Autor | `.pre-commit-config.yaml` / E10 |
| **G1** | Pre-push / local | Suite unitaria y de caracterización en verde + `lint-imports` sin violaciones | Hard (impide abrir PR listo) | Autor | `Makefile` / E7, E9 |
| **G2** | Pull Request (CI) | `ruff`, `pytest` con cobertura $\ge 80\%$, `lint-imports`, Semgrep SAST, auditoría SCA y SonarCloud Quality Gate en verde | Hard (check obligatorio en ruleset) | GitHub Actions | `.github/workflows/calidad.yml` / E12, E13 |
| **G3** | Fusión a `main` | Al menos 1 aprobación de `CODEOWNERS` (`gmg331`), conversaciones resueltas y rama actualizada | Hard (ruleset de `main`) | Revisor | Ruleset `main protegida` / E2b, E14 |

## 8. Seguridad y cadena de suministro · Lab 2 y Lab 4
- **SAST:** Análisis estático en cada PR mediante Semgrep (reglas propias para inyección SQL y secrets) y SonarCloud.
- **SCA (Dependencias):** Monitorización continua con Dependabot (`.github/dependabot.yml` semanal para `pip` y `github-actions`) y auditoría de dependencias en CI. Corrección inmediata de `python-multipart==0.0.17` (CVE conocida).
- **Gestión de secretos:** Prohibición de credenciales en el código; configuración exclusiva mediante variables de entorno (`DATABASE_URL`, `SMTP_HOST`, `SMTP_PORT`) y bloqueo por hooks en local y CI.
- **Plazos de remediación:** Críticas $\le 48\text{ h}$; Altas $\le 7\text{ días}$; Medias $\le 30\text{ días}$.

## 9. Despliegue y gestión de cambios · Lab 4
*(Se completará en el Lab 4).*

## 10. Observabilidad e incidentes · Lab 5
*(Se completará en el Lab 5).*

## 11. Fiabilidad y resiliencia · Lab 5
*(Se completará en el Lab 5).*

## 12. Métricas e informes · Lab 2 (línea base) y Lab 5
Línea base medida en el punto de partida (versión `0.9.0` heredada):
- **Hallazgos de linter (`ruff check --select ALL src/`):** 53 avisos/errores (evidencia E3).
- **Vulnerabilidades en código detectadas manualmente:** 1 inyección SQL en `ServicioCitas.historial` (`f" WHERE telefono = '{tel}'"`) y 1 fallo de lógica de solapamiento de citas en `ServicioCitas.reservar`.
- **Credenciales por defecto en código:** 1 cadena de conexión con usuario/contraseña por defecto en `servicio_citas.py:33` (evidencia E4).
- **Dependencias vulnerables:** `python-multipart==0.0.17` en `requirements.txt` (evidencia E5).
- **Pruebas iniciales:** 1 prueba de caracterización (`tests/caracterizacion/test_ejemplo_reservar.py`), 0 pruebas unitarias.

## 13. Riesgos · Lab 2
| ID | Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|---|
| R-1 | Regresión funcional al desacoplar `ServicioCitas` | Alta | Alto | Crear batería de $\ge 12$ pruebas de caracterización con EP/BVA antes de tocar la lógica (Parte E). |
| R-2 | Exposición de datos clínicos por inyección SQL en `/pacientes/{telefono}/citas` | Media | Crítico | Sustituir interpolación por consultas parametrizadas y añadir regla Semgrep en `G2`. |
| R-3 | Solapamiento de citas médicas por comprobación exacta de `inicio` | Alta | Alto | Documentar comportamiento heredado en caracterización y corregir/aislar regla de solapamiento en el dominio. |
| R-4 | Acoplamiento futuro de frameworks en la capa de dominio | Media | Medio | Imponer contratos de capas mediante `import-linter` en `G1` y `G2`. |

## 14. Mejora continua y revisión · Lab 2
- **Frecuencia de revisión:** Al cierre de cada laboratorio (Labs 2 a 5) y tras cualquier incidente de calidad o seguridad.
- **Aprobación e historial:** Toda modificación del Plan de ACS se tramita mediante Pull Request revisado y aprobado, quedando trazada en la tabla de versiones superior y en el historial de Git de `docs/quality/PLAN-ACS.md`.

---

## 9. Cierre y resultados medidos (Versión v1.0)

Tras completar las pruebas de caracterización, la refactorización en arquitectura en capas (`ADR-0002`) y la activación de los Quality Gates `G0`–`G3` (`ADR-0003`), el estado verificado del sistema frente a la línea base (`v0.1`) es:

| Métrica | Línea base (`v0.1`) | Resultado final (`v1.0`) | Evidencia |
|---|---|---|---|
| Hallazgos Ruff (`ruff check .` / calidad del proyecto) | 53 hallazgos (`--select ALL`) | 0 hallazgos (`ruff check .`) | `E3` → `E13` |
| Pruebas automatizadas | 0 pruebas | 28 pruebas (24 caracterización + 4 unitarias) | `E6`, `E8` |
| Cobertura de líneas en `src/` | 0 % | 99 % global (100 % en `dominio`, `aplicacion`, `api`) | `E7` → `E8` |
| Contratos de arquitectura (`import-linter`) | Sin contratos (monolito) | 3 contratos cumplidos, 0 rotos | `E9` |
| Secretos hardcodeados | 1 (`servicio_citas.py:33`) | 0 secretos (`gitleaks` + `.semgrep/`) | `E4` → `E10` |
| Vulnerabilidades altas/críticas en dependencias | 1 (`python-multipart==0.0.17`) | 0 vulnerabilidades (`Trivy` en verde) | `E5` → `E11`, `E12` |
| Quality Gate SonarQube Cloud (`G2`) | Sin analizar | Passed (`Sonar way`) | `E12` |
