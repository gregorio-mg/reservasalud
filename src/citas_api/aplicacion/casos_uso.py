"""Casos de uso de reserva, cancelación y consulta de historial de citas."""

from citas_api.aplicacion.puertos import NotificadorSMS, Reloj, RepositorioCitas
from citas_api.dominio.agenda import Franja, solapa
from citas_api.dominio.modelos import (
    ErrorConflicto,
    validar_cancelacion,
    validar_y_calcular_franja,
)


class GestorCitas:
    def __init__(
        self,
        repositorio: RepositorioCitas,
        notificador: NotificadorSMS,
        reloj: Reloj,
    ) -> None:
        self._repo = repositorio
        self._sms = notificador
        self._reloj = reloj

    def reservar(self, datos: dict) -> dict:
        tel, inicio, fin = validar_y_calcular_franja(
            paciente=datos.get("paciente", ""),
            telefono=datos.get("telefono", ""),
            especialidad=datos.get("especialidad", ""),
            inicio_iso=datos.get("inicio", ""),
            ahora=self._reloj.ahora(),
        )
        esp = datos["especialidad"]
        profesionales = self._repo.profesionales_por_especialidad(esp)
        elegido = None
        for prof in profesionales:
            candidata = Franja(profesional_id=prof.id, inicio=inicio, fin=fin)
            ocupadas = self._repo.franjas_activas(prof.id)
            if not any(solapa(candidata, o) for o in ocupadas):
                elegido = prof
                break
        if elegido is None:
            raise ErrorConflicto("No hay profesionales libres")

        cita = self._repo.crear_cita(
            profesional=elegido,
            paciente=datos["paciente"],
            telefono=tel,
            especialidad=esp,
            inicio=inicio,
            fin=fin,
        )
        cuerpo = (
            f"ReservaSalud: cita de {esp} el {inicio.strftime('%d/%m/%Y')} "
            f"a las {inicio.strftime('%H:%M')} con {elegido.nombre}. Ref. {cita.id}"
        )
        self._sms.enviar(tel, "Cita confirmada", cuerpo)
        return {
            "id": cita.id,
            "profesional": cita.profesional_nombre,
            "especialidad": cita.especialidad,
            "inicio": cita.inicio.isoformat(),
            "fin": cita.fin.isoformat(),
        }

    def cancelar(self, cita_id: int) -> None:
        cita = validar_cancelacion(self._repo.obtener_cita(cita_id), self._reloj.ahora())
        self._repo.marcar_cancelada(cita_id)
        cuerpo = (
            f"ReservaSalud: se ha cancelado su cita de {cita.especialidad} del "
            f"{cita.inicio.strftime('%d/%m/%Y')} a las {cita.inicio.strftime('%H:%M')}. "
            f"Ref. {cita_id}"
        )
        self._sms.enviar(cita.telefono, "Cita cancelada", cuerpo)

    def historial(self, telefono: str) -> list[dict]:
        tel = telefono.replace(" ", "")
        citas = self._repo.historial_por_telefono(tel)
        return [
            {
                "id": c.id,
                "profesional": c.profesional_nombre,
                "especialidad": c.especialidad,
                "inicio": c.inicio.isoformat(),
                "fin": c.fin.isoformat(),
                "estado": c.estado,
            }
            for c in citas
        ]
