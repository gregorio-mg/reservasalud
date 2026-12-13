"""Dobles de prueba en memoria para ejecutar los casos de uso sin Docker."""

from datetime import datetime

from citas_api.dominio.agenda import Franja
from citas_api.dominio.modelos import PROFESIONALES_INICIALES, Cita, Profesional


class RelojFijo:
    def __init__(self, instante: datetime) -> None:
        self._ahora = instante

    def avanzar(self, nuevo_instante: datetime) -> None:
        self._ahora = nuevo_instante

    def ahora(self) -> datetime:
        return self._ahora


class NotificadorMemoria:
    def __init__(self) -> None:
        self.enviados: list[dict[str, str]] = []

    def enviar(self, telefono: str, asunto: str, cuerpo: str) -> None:
        self.enviados.append({"telefono": telefono, "asunto": asunto, "cuerpo": cuerpo})


class RepositorioMemoria:
    def __init__(self) -> None:
        self.profesionales = [
            Profesional(id=idx, nombre=nombre, especialidad=esp)
            for idx, (nombre, esp) in enumerate(PROFESIONALES_INICIALES, start=1)
        ]
        self.citas: dict[int, Cita] = {}
        self._secuencia = 1

    def profesionales_por_especialidad(self, especialidad: str) -> list[Profesional]:
        return [p for p in self.profesionales if p.especialidad == especialidad]

    def franjas_activas(self, profesional_id: int) -> list[Franja]:
        return [
            Franja(profesional_id=c.profesional_id, inicio=c.inicio, fin=c.fin)
            for c in self.citas.values()
            if c.profesional_id == profesional_id and c.estado == "activa"
        ]

    def crear_cita(
        self,
        profesional: Profesional,
        paciente: str,
        telefono: str,
        especialidad: str,
        inicio: datetime,
        fin: datetime,
    ) -> Cita:
        cita = Cita(
            id=self._secuencia,
            profesional_id=profesional.id,
            profesional_nombre=profesional.nombre,
            paciente=paciente,
            telefono=telefono,
            especialidad=especialidad,
            inicio=inicio,
            fin=fin,
            estado="activa",
        )
        self._secuencia += 1
        self.citas[cita.id] = cita
        return cita

    def obtener_cita(self, cita_id: int) -> Cita | None:
        return self.citas.get(cita_id)

    def marcar_cancelada(self, cita_id: int) -> None:
        cita = self.citas[cita_id]
        self.citas[cita_id] = Cita(
            id=cita.id,
            profesional_id=cita.profesional_id,
            profesional_nombre=cita.profesional_nombre,
            paciente=cita.paciente,
            telefono=cita.telefono,
            especialidad=cita.especialidad,
            inicio=cita.inicio,
            fin=cita.fin,
            estado="cancelada",
        )

    def historial_por_telefono(self, telefono: str) -> list[Cita]:
        return sorted(
            [c for c in self.citas.values() if c.telefono == telefono],
            key=lambda c: c.inicio,
        )
