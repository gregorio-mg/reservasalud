"""Ensamblaje de la aplicación HTTP de citas de ReservaSalud."""

from fastapi import FastAPI

from citas_api.adaptadores.infraestructura import (
    NotificadorSMTP,
    RelojSistema,
    RepositorioPostgres,
)
from citas_api.api.rutas import crear_router
from citas_api.aplicacion.casos_uso import GestorCitas


def crear_app() -> FastAPI:
    aplicacion = FastAPI(title="ReservaSalud · citas-api", version="1.0.0")
    gestor = GestorCitas(
        repositorio=RepositorioPostgres(),
        notificador=NotificadorSMTP(),
        reloj=RelojSistema(),
    )
    aplicacion.include_router(crear_router(gestor))
    return aplicacion


app = crear_app()
