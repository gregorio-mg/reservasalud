"""Entidades y reglas de negocio puras de ReservaSalud."""

from dataclasses import dataclass
from datetime import datetime, time, timedelta

DURACIONES: dict[str, int] = {
    "cardiologia": 45,
    "dermatologia": 30,
    "medicina_general": 30,
}

PROFESIONALES_INICIALES: list[tuple[str, str]] = [
    ("Dra. Lucía Ferrer", "cardiologia"),
    ("Dr. Andrés Molina", "cardiologia"),
    ("Dra. Carmen Ibáñez", "cardiologia"),
    ("Dr. Pablo Santos", "dermatologia"),
    ("Dra. Elena Vidal", "dermatologia"),
    ("Dr. Javier Ortega", "medicina_general"),
    ("Dra. Nuria Campos", "medicina_general"),
    ("Dr. Sergio Prieto", "medicina_general"),
]


class ErrorDominio(Exception):
    """Error base del dominio de citas."""


class ErrorValidacion(ErrorDominio):
    """Datos de entrada o regla horaria incumplida."""


class ErrorConflicto(ErrorDominio):
    """Conflicto de estado o disponibilidad."""


class ErrorNoEncontrado(ErrorDominio):
    """Recurso inexistente."""


@dataclass(frozen=True)
class Profesional:
    id: int
    nombre: str
    especialidad: str


@dataclass(frozen=True)
class Cita:
    id: int
    profesional_id: int
    profesional_nombre: str
    paciente: str
    telefono: str
    especialidad: str
    inicio: datetime
    fin: datetime
    estado: str = "activa"


def normalizar_telefono(telefono: str) -> str:
    tel = telefono.replace(" ", "")
    if not tel.lstrip("+").isdigit() or len(tel.lstrip("+")) < 9:
        raise ErrorValidacion("Teléfono no válido")
    return tel


def validar_y_calcular_franja(
    paciente: str,
    telefono: str,
    especialidad: str,
    inicio_iso: str,
    ahora: datetime,
) -> tuple[str, datetime, datetime]:
    """Valida una solicitud de cita y devuelve (telefono_normalizado, inicio, fin)."""
    if especialidad not in DURACIONES:
        raise ErrorValidacion("Especialidad desconocida")
    if not paciente or not telefono:
        raise ErrorValidacion("Faltan datos del paciente")
    tel = normalizar_telefono(telefono)
    try:
        inicio = datetime.fromisoformat(inicio_iso)
    except ValueError as exc:
        raise ErrorValidacion("Fecha no válida") from exc
    if inicio < ahora:
        raise ErrorValidacion("No se puede reservar en el pasado")
    if inicio.weekday() >= 5:
        raise ErrorValidacion("La consulta no abre en fin de semana")
    if inicio.minute % 15 != 0 or inicio.second != 0:
        raise ErrorValidacion("Las citas empiezan cada 15 minutos")
    if inicio.time() < time(8, 0) or inicio.time() > time(19, 30):
        raise ErrorValidacion("Fuera del horario de consulta")
    fin = inicio + timedelta(minutes=DURACIONES[especialidad])
    return tel, inicio, fin


def validar_cancelacion(cita: Cita | None, ahora: datetime) -> Cita:
    """Comprueba si una cita puede cancelarse según las reglas de negocio."""
    if cita is None:
        raise ErrorNoEncontrado("La cita no existe")
    if cita.estado != "activa":
        raise ErrorConflicto("La cita ya estaba cancelada")
    if cita.inicio < ahora:
        raise ErrorConflicto("La cita ya ha pasado")
    if cita.inicio - ahora < timedelta(hours=24):
        raise ErrorConflicto("Solo se puede cancelar con 24 horas de antelación")
    return cita
