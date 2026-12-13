"""Pruebas unitarias de dominio y casos de uso con dobles (Parte G)."""

from datetime import datetime

import pytest

from citas_api.aplicacion.casos_uso import GestorCitas
from citas_api.dominio.modelos import ErrorConflicto, ErrorNoEncontrado, ErrorValidacion
from tests.unit.dobles import NotificadorMemoria, RelojFijo, RepositorioMemoria


@pytest.fixture
def contexto():
    ahora = datetime(2026, 12, 14, 9, 0)  # Lunes
    repo = RepositorioMemoria()
    sms = NotificadorMemoria()
    reloj = RelojFijo(ahora)
    gestor = GestorCitas(repositorio=repo, notificador=sms, reloj=reloj)
    return gestor, repo, sms, reloj


def test_reserva_cardiologia_evita_solapamiento_parcial(contexto):
    gestor, _, sms, _ = contexto
    # Cardiología dura 45 min: 10:00 -> 10:45
    c1 = gestor.reservar(
        {
            "paciente": "Ana Ruiz",
            "telefono": "+34600100100",
            "especialidad": "cardiologia",
            "inicio": "2026-12-15T10:00:00",
        }
    )
    assert c1["profesional"] == "Dra. Lucía Ferrer"
    assert c1["fin"] == "2026-12-15T10:45:00"

    # Otra cita a las 10:30 se solapa con [10:00, 10:45), debe asignar al segundo cardiólogo
    c2 = gestor.reservar(
        {
            "paciente": "Luis Gómez",
            "telefono": "+34600200200",
            "especialidad": "cardiologia",
            "inicio": "2026-12-15T10:30:00",
        }
    )
    assert c2["profesional"] == "Dr. Andrés Molina"
    assert len(sms.enviados) == 2


def test_cancelacion_con_menos_de_24h_es_rechazada(contexto):
    gestor, _, _, reloj = contexto
    cita = gestor.reservar(
        {
            "paciente": "Ana Ruiz",
            "telefono": "+34600100100",
            "especialidad": "dermatologia",
            "inicio": "2026-12-15T10:00:00",
        }
    )
    # Avanzamos el reloj a 23h antes de la cita
    reloj.avanzar(datetime(2026, 12, 14, 11, 0))
    with pytest.raises(ErrorConflicto, match="24 horas"):
        gestor.cancelar(cita["id"])


def test_cancelar_cita_inexistente_o_pasada(contexto):
    gestor, _, _, reloj = contexto
    with pytest.raises(ErrorNoEncontrado):
        gestor.cancelar(999)

    cita = gestor.reservar(
        {
            "paciente": "Ana Ruiz",
            "telefono": "+34600100100",
            "especialidad": "dermatologia",
            "inicio": "2026-12-15T10:00:00",
        }
    )
    reloj.avanzar(datetime(2026, 12, 16, 10, 0))
    with pytest.raises(ErrorConflicto, match="ya ha pasado"):
        gestor.cancelar(cita["id"])


def test_validacion_fecha_invalida_rechaza_con_error_dominio(contexto):
    gestor, _, _, _ = contexto
    with pytest.raises(ErrorValidacion, match="Fecha no válida"):
        gestor.reservar(
            {
                "paciente": "Ana Ruiz",
                "telefono": "+34600100100",
                "especialidad": "dermatologia",
                "inicio": "fecha-invalida",
            }
        )
