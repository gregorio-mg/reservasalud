"""Puertos (interfaces) de infraestructura requeridos por los casos de uso."""

from datetime import datetime
from typing import Protocol

from citas_api.dominio.agenda import Franja
from citas_api.dominio.modelos import Cita, Profesional


class Reloj(Protocol):
    def ahora(self) -> datetime: ...


class NotificadorSMS(Protocol):
    def enviar(self, telefono: str, asunto: str, cuerpo: str) -> None: ...


class RepositorioCitas(Protocol):
    def profesionales_por_especialidad(self, especialidad: str) -> list[Profesional]: ...
    def franjas_activas(self, profesional_id: int) -> list[Franja]: ...
    def crear_cita(
        self,
        profesional: Profesional,
        paciente: str,
        telefono: str,
        especialidad: str,
        inicio: datetime,
        fin: datetime,
    ) -> Cita: ...
    def obtener_cita(self, cita_id: int) -> Cita | None: ...
    def marcar_cancelada(self, cita_id: int) -> None: ...
    def historial_por_telefono(self, telefono: str) -> list[Cita]: ...
