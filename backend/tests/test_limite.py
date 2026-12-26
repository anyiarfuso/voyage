import pytest

from app import config, limite


@pytest.fixture
def con_limite(monkeypatch):
    monkeypatch.setattr(config, "LIMITE_PEDIDOS", True)
    limite.reiniciar()
    yield
    limite.reiniciar()


def test_frena_intentos_de_acceso_seguidos(cliente, con_limite):
    for i in range(10):
        respuesta = cliente.post("/sesion", json={"mail": f"nadie{i}@voyage.test", "contrasenia": "Incorrecta1"})
        assert respuesta.status_code == 401
    respuesta = cliente.post("/sesion", json={"mail": "otro@voyage.test", "contrasenia": "Incorrecta1"},
                             headers={"Origin": "http://localhost:8081"})
    assert respuesta.status_code == 429
    assert respuesta.json()["detail"]["codigo"] == "limite"
    assert 1 <= int(respuesta.headers["retry-after"]) <= 60
    assert respuesta.headers["access-control-allow-origin"] == "http://localhost:8081"
    assert cliente.get("/hola").status_code == 200


def test_frena_la_generacion_con_ia(cliente, con_limite):
    for _ in range(5):
        assert cliente.post("/itinerarios/propuesta", json={}).status_code != 429
    assert cliente.post("/itinerarios/propuesta", json={}).status_code == 429
    assert cliente.post("/sesion", json={"mail": "ana@voyage.test", "contrasenia": "Prueba123"}).status_code == 200


def test_la_ventana_se_libera_con_el_tiempo(con_limite):
    clave = ("acceso", "1.2.3.4")
    for i in range(10):
        assert limite.anotar(clave, 10, 100 + i) == 0
    assert limite.anotar(clave, 10, 120) == 40
    assert limite.anotar(clave, 10, 160) == 0


def test_sin_limite_no_frena(cliente):
    for i in range(12):
        assert cliente.post("/sesion", json={"mail": f"nadie{i}@voyage.test", "contrasenia": "Incorrecta1"}).status_code == 401