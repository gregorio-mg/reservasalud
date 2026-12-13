"""Adaptadores reales de persistencia (PostgreSQL), notificaciones (SMTP) y reloj."""

import os
import smtplib
from datetime import datetime
from email.message import EmailMessage

from sqlalchemy import create_engine, text

from citas_api.dominio.agenda import Franja
from citas_api.dominio.modelos import PROFESIONALES_INICIALES, Cita, Profesional


class RelojSistema:
    def ahora(self) -> datetime:
        return datetime.now()


class NotificadorSMTP:
    def __init__(self, host: str | None = None, port: int | None = None) -> None:
        self.host = host or os.environ.get("SMTP_HOST", "localhost")
        self.port = port or int(os.environ.get("SMTP_PORT", "11025"))

    def enviar(self, telefono: str, asunto: str, cuerpo: str) -> None:
        msg = EmailMessage()
        msg["From"] = "avisos@reservasalud.test"
        msg["To"] = f"{telefono.lstrip('+')}@sms.reservasalud.test"
        msg["Subject"] = asunto
        msg.set_content(cuerpo)
        with smtplib.SMTP(self.host, self.port, timeout=10) as smtp:
            smtp.send_message(msg)


class RepositorioPostgres:
    def __init__(self, url: str | None = None) -> None:
        db_url = url or os.environ.get("DATABASE_URL")
        if not db_url:
            raise RuntimeError("Falta la variable de entorno DATABASE_URL")
        self.engine = create_engine(db_url)
        self._inicializar_esquema()

    def _inicializar_esquema(self) -> None:
        with self.engine.begin() as conn:
            conn.execute(
                text(
                    "CREATE TABLE IF NOT EXISTS profesionales ("
                    " id SERIAL PRIMARY KEY, nombre TEXT NOT NULL,"
                    " especialidad TEXT NOT NULL)"
                )
            )
            conn.execute(
                text(
                    "CREATE TABLE IF NOT EXISTS citas ("
                    " id SERIAL PRIMARY KEY,"
                    " profesional_id INTEGER NOT NULL REFERENCES profesionales(id),"
                    " paciente TEXT NOT NULL, telefono TEXT NOT NULL,"
                    " especialidad TEXT NOT NULL, inicio TIMESTAMP NOT NULL,"
                    " fin TIMESTAMP NOT NULL, estado TEXT NOT NULL DEFAULT 'activa')"
                )
            )
            n = conn.execute(text("SELECT count(*) FROM profesionales")).scalar()
            if n == 0:
                for nombre, esp in PROFESIONALES_INICIALES:
                    conn.execute(
                        text("INSERT INTO profesionales (nombre, especialidad) VALUES (:n, :e)"),
                        {"n": nombre, "e": esp},
                    )

    def profesionales_por_especialidad(self, especialidad: str) -> list[Profesional]:
        with self.engine.connect() as conn:
            filas = conn.execute(
                text(
                    "SELECT id, nombre, especialidad FROM profesionales"
                    " WHERE especialidad = :e ORDER BY id"
                ),
                {"e": especialidad},
            ).all()
        return [Profesional(id=f.id, nombre=f.nombre, especialidad=f.especialidad) for f in filas]

    def franjas_activas(self, profesional_id: int) -> list[Franja]:
        with self.engine.connect() as conn:
            filas = conn.execute(
                text(
                    "SELECT profesional_id, inicio, fin FROM citas"
                    " WHERE profesional_id = :p AND estado = 'activa'"
                ),
                {"p": profesional_id},
            ).all()
        return [Franja(profesional_id=f.profesional_id, inicio=f.inicio, fin=f.fin) for f in filas]

    def crear_cita(
        self,
        profesional: Profesional,
        paciente: str,
        telefono: str,
        especialidad: str,
        inicio: datetime,
        fin: datetime,
    ) -> Cita:
        with self.engine.begin() as conn:
            nuevo_id = conn.execute(
                text(
                    "INSERT INTO citas (profesional_id, paciente, telefono, especialidad,"
                    " inicio, fin) VALUES (:p, :pa, :t, :e, :i, :f) RETURNING id"
                ),
                {
                    "p": profesional.id,
                    "pa": paciente,
                    "t": telefono,
                    "e": especialidad,
                    "i": inicio,
                    "f": fin,
                },
            ).scalar_one()
        return Cita(
            id=nuevo_id,
            profesional_id=profesional.id,
            profesional_nombre=profesional.nombre,
            paciente=paciente,
            telefono=telefono,
            especialidad=especialidad,
            inicio=inicio,
            fin=fin,
            estado="activa",
        )

    def obtener_cita(self, cita_id: int) -> Cita | None:
        with self.engine.connect() as conn:
            f = conn.execute(
                text(
                    "SELECT c.id, c.profesional_id, p.nombre AS prof_nombre, c.paciente,"
                    " c.telefono, c.especialidad, c.inicio, c.fin, c.estado"
                    " FROM citas c JOIN profesionales p ON p.id = c.profesional_id"
                    " WHERE c.id = :id"
                ),
                {"id": cita_id},
            ).first()
        if f is None:
            return None
        return Cita(
            id=f.id,
            profesional_id=f.profesional_id,
            profesional_nombre=f.prof_nombre,
            paciente=f.paciente,
            telefono=f.telefono,
            especialidad=f.especialidad,
            inicio=f.inicio,
            fin=f.fin,
            estado=f.estado,
        )

    def marcar_cancelada(self, cita_id: int) -> None:
        with self.engine.begin() as conn:
            conn.execute(
                text("UPDATE citas SET estado = 'cancelada' WHERE id = :id"),
                {"id": cita_id},
            )

    def historial_por_telefono(self, telefono: str) -> list[Cita]:
        with self.engine.connect() as conn:
            filas = conn.execute(
                text(
                    "SELECT c.id, c.profesional_id, p.nombre AS prof_nombre, c.paciente,"
                    " c.telefono, c.especialidad, c.inicio, c.fin, c.estado"
                    " FROM citas c JOIN profesionales p ON p.id = c.profesional_id"
                    " WHERE c.telefono = :tel ORDER BY c.inicio"
                ),
                {"tel": telefono},
            ).all()
        return [
            Cita(
                id=f.id,
                profesional_id=f.profesional_id,
                profesional_nombre=f.prof_nombre,
                paciente=f.paciente,
                telefono=f.telefono,
                especialidad=f.especialidad,
                inicio=f.inicio,
                fin=f.fin,
                estado=f.estado,
            )
            for f in filas
        ]
