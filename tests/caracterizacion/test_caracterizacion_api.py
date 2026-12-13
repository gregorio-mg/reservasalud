"""Suite de pruebas de caracterización de citas-api (Parte E).

Fija el comportamiento observable del código heredado mediante particiones de
equivalencia (EP) y análisis de valores frontera (BVA) antes de refactorizar.
"""

from datetime import datetime, timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_salud_devuelve_ok(cliente):
    r = cliente.get("/salud")
    assert r.status_code == 200
    assert r.json() == {"estado": "ok"}


def test_especialidades_devuelve_catalogo_y_duraciones(cliente):
    r = cliente.get("/especialidades")
    assert r.status_code == 200
    assert r.json() == [
        {"especialidad": "cardiologia", "duracion_min": 45},
        {"especialidad": "dermatologia", "duracion_min": 30},
        {"especialidad": "medicina_general", "duracion_min": 30},
    ]


@pytest.mark.parametrize(
    ("especialidad", "duracion_min", "primer_profesional"),
    [
        ("cardiologia", 45, "Dra. Lucía Ferrer"),
        ("dermatologia", 30, "Dr. Pablo Santos"),
        ("medicina_general", 30, "Dr. Javier Ortega"),
    ],
)
def test_reservar_por_especialidad_calcula_duracion_y_asigna_medico(
    cliente, especialidad, duracion_min, primer_profesional
):
    inicio = dia_laborable(hora=10, minuto=0)
    r = cliente.post(
        "/citas",
        json=solicitud(especialidad=especialidad, inicio=inicio.isoformat()),
    )
    assert r.status_code == 201
    datos = r.json()
    assert datos["profesional"] == primer_profesional
    assert datos["fin"] == (inicio + timedelta(minutes=duracion_min)).isoformat()


@pytest.mark.parametrize(
    ("hora", "minuto", "esperado"),
    [
        (7, 45, 422),   # frontera inferior inválida
        (8, 0, 201),    # frontera inferior válida
        (12, 15, 201),  # múltiplo válido de 15 min
        (12, 10, 422),  # minuto no múltiplo de 15
        (19, 30, 201),  # frontera superior válida
        (19, 45, 422),  # frontera superior inválida
    ],
)
def test_reservar_fronteras_horario_y_minutos(cliente, hora, minuto, esperado):
    inicio = dia_laborable(hora=hora, minuto=minuto)
    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))
    assert r.status_code == esperado


@pytest.mark.parametrize(
    "telefono",
    [
        "",
        "12345678",      # 8 dígitos (frontera inválida)
        "abcdefghi",     # no numérico
    ],
)
def test_reservar_rechaza_telefonos_invalidos(cliente, telefono):
    r = cliente.post("/citas", json=solicitud(telefono=telefono))
    assert r.status_code == 422


def test_reservar_acepta_telefono_de_9_digitos_con_espacios(cliente):
    r = cliente.post("/citas", json=solicitud(telefono="+34 600 111 222"))
    assert r.status_code == 201


def test_reservar_rechaza_especialidad_desconocida(cliente):
    r = cliente.post("/citas", json=solicitud(especialidad="traumatologia"))
    assert r.status_code == 422
    assert r.json()["detail"] == "Especialidad desconocida"


def test_reservar_rechaza_paciente_vacio(cliente):
    r = cliente.post("/citas", json=solicitud(paciente=""))
    assert r.status_code == 422
    assert r.json()["detail"] == "Faltan datos del paciente"


def test_reservar_rechaza_fecha_malformada_o_en_pasado(cliente):
    r_mal = cliente.post("/citas", json=solicitud(inicio="no-es-fecha"))
    assert r_mal.status_code == 422

    ayer = (datetime.now() - timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0)
    r_pasado = cliente.post("/citas", json=solicitud(inicio=ayer.isoformat()))
    assert r_pasado.status_code == 422
    assert r_pasado.json()["detail"] == "No se puede reservar en el pasado"


def test_reservar_rechaza_fin_de_semana(cliente):
    d = datetime.now() + timedelta(days=7)
    while d.weekday() < 5:
        d += timedelta(days=1)
    sabado = d.replace(hour=10, minute=0, second=0, microsecond=0)
    r = cliente.post("/citas", json=solicitud(inicio=sabado.isoformat()))
    assert r.status_code == 422
    assert r.json()["detail"] == "La consulta no abre en fin de semana"


def test_reservar_asigna_siguiente_profesional_y_devuelve_409_si_todos_ocupados(cliente):
    inicio = dia_laborable(hora=11, minuto=0).isoformat()
    # Dermatología tiene 2 profesionales (Dr. Pablo Santos y Dra. Elena Vidal)
    r1 = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))
    r2 = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))
    r3 = cliente.post("/citas", json=solicitud(especialidad="dermatologia", inicio=inicio))

    assert r1.status_code == 201
    assert r1.json()["profesional"] == "Dr. Pablo Santos"
    assert r2.status_code == 201
    assert r2.json()["profesional"] == "Dra. Elena Vidal"
    assert r3.status_code == 409
    assert r3.json()["detail"] == "No hay profesionales libres"


def test_cancelar_cita_con_mas_de_24h_envia_sms_y_libera_hueco(cliente, buzon_sms):
    inicio = dia_laborable(dias_vista=7, hora=12, minuto=0).isoformat()
    creada = cliente.post("/citas", json=solicitud(inicio=inicio)).json()
    buzon_sms.limpiar()

    r_del = cliente.delete(f"/citas/{creada['id']}")
    assert r_del.status_code == 204

    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["asunto"] == "Cita cancelada"

    # Al volver a cancelar la misma cita devuelve 409
    r_del_2 = cliente.delete(f"/citas/{creada['id']}")
    assert r_del_2.status_code == 409


def test_cancelar_cita_inexistente_devuelve_404(cliente):
    r = cliente.delete("/citas/99999")
    assert r.status_code == 404


def test_historial_paciente_devuelve_citas_ordenadas_y_refleja_cancelacion(cliente):
    tel = "+34611222333"
    t1 = dia_laborable(dias_vista=7, hora=9, minuto=0).isoformat()
    t2 = dia_laborable(dias_vista=7, hora=10, minuto=0).isoformat()

    c2 = cliente.post("/citas", json=solicitud(telefono=tel, inicio=t2)).json()
    c1 = cliente.post("/citas", json=solicitud(telefono=tel, inicio=t1)).json()
    cliente.delete(f"/citas/{c2['id']}")

    r = cliente.get(f"/pacientes/{tel}/citas")
    assert r.status_code == 200
    lista = r.json()
    assert len(lista) == 2
    assert lista[0]["id"] == c1["id"]
    assert lista[0]["estado"] == "activa"
    assert lista[1]["id"] == c2["id"]
    assert lista[1]["estado"] == "cancelada"
