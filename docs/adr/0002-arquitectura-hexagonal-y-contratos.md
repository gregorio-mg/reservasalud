# ADR-0002: Separación en arquitectura en capas y contratos con import-linter

- **Estado:** aceptada
- **Fecha:** 2026-12-13
- **Decisores:** Equipo de Calidad y Arquitectura de ReservaSalud

## Contexto
En el código heredado, `ServicioCitas` acoplaba reglas clínicas, persistencia SQL (con una concatenación vulnerable en `historial`), envío SMTP y excepciones HTTP de FastAPI, además de impedir pruebas unitarias rápidas sin PostgreSQL/Mailpit y provocar solapamientos parciales en citas de 45 minutos.

## Opciones consideradas
1. **Refactorizar dentro del mismo módulo dividendo solo en funciones:** Reduce tamaño de archivo pero mantiene acoplados dominio, SQLAlchemy y FastAPI.
2. **Separar en cuatro capas (`dominio`, `aplicacion`, `adaptadores`, `api`) con puertos/dobles y contratos automatizados (`import-linter`):** Aísla las reglas de negocio puras, parametriza todas las consultas SQL, corrige el solapamiento de intervalos y hace cumplir las fronteras de dependencia mediante `lint-imports`.
3. **Mantener `ServicioCitas` y añadir solo wrappers:** No resuelve la deuda estructural ni el requisito RC-6.

## Decisión
Elegimos la **opción 2**: dividir `citas_api` en `dominio`, `aplicacion`, `adaptadores` y `api`, eliminar `servicio_citas.py`, crear dobles en memoria (`tests/unit/dobles.py`) y blindar las reglas de dependencia en `pyproject.toml` mediante `import-linter` (`include_external_packages = true`).

## Consecuencias
- **Positivas:** Pruebas unitarias ejecutadas en milisegundos; 0 concatenaciones SQL; corrección del bug de solapamiento; verificación automática de arquitectura en `G1` y `G2`.
- **Negativas (lo que aceptamos pagar):** Mayor número de archivos y necesidad de mantener dobles sincronizados con los puertos.
- **Cómo sabremos si nos equivocamos (indicador y umbral):** Si `lint-imports` detecta violaciones de dependencias entre capas o si la cobertura en `dominio` cae por debajo del 90 %.
