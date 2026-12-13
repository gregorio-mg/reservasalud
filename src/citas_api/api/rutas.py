"""Rutas FastAPI que adaptan HTTP a los casos de uso de citas."""

from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel

from citas_api.aplicacion.casos_uso import GestorCitas
from citas_api.dominio.modelos import (
    DURACIONES,
    ErrorConflicto,
    ErrorNoEncontrado,
    ErrorValidacion,
)


class SolicitudCita(BaseModel):
    paciente: str
    telefono: str
    especialidad: str
    inicio: str


def crear_router(gestor: GestorCitas) -> APIRouter:
    router = APIRouter()

    @router.get("/salud")
    def salud():
        return {"estado": "ok"}

    @router.get("/especialidades")
    def especialidades():
        return [{"especialidad": e, "duracion_min": d} for e, d in DURACIONES.items()]

    @router.post("/citas", status_code=201)
    def reservar(solicitud: SolicitudCita):
        try:
            return gestor.reservar(solicitud.model_dump())
        except ErrorValidacion as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except ErrorConflicto as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    @router.delete("/citas/{cita_id}", status_code=204)
    def cancelar(cita_id: int):
        try:
            gestor.cancelar(cita_id)
            return Response(status_code=204)
        except ErrorNoEncontrado as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ErrorConflicto as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    @router.get("/pacientes/{telefono}/citas")
    def historial(telefono: str):
        return gestor.historial(telefono)

    return router
