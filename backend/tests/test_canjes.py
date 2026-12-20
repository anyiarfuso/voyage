import re
from datetime import datetime, timedelta

import pytest

from app.controladores import controlador_canjear_promocion
from tests.test_comercios import CUIT
from tests.test_promociones import comercio_aprobado, promo


@pytest.fixture(autouse=True)
def limpiar_intentos():
    controlador_canjear_promocion.intentos_validacion.clear()
    yield
    controlador_canjear_promocion.intentos_validacion.clear()


def con_promocion(cliente, entrar, bd, **cambios):
    cabecera_comercio = comercio_aprobado(cliente, entrar, bd)
    respuesta = cliente.post("/comercios/promociones", headers=cabecera_comercio, json=promo(**cambios))
    assert respuesta.status_code == 200, respuesta.text
    return cabecera_comercio, respuesta.json()["id_promocion"]


def pedir_codigo(cliente, cabecera, id_promocion):
    return cliente.post(f"/promociones/{CUIT}/{id_promocion}/codigo", headers=cabecera)


def test_promociones_en_el_itinerario(cliente, entrar, bd):
    con_promocion(cliente, entrar, bd)
    id_itinerario = bd("SELECT id_itinerario FROM ITINERARIOS")[0]["id_itinerario"]
    cairo = bd("SELECT a.id_actividad FROM ACTIVIDADES a JOIN PUNTO_DE_INTERES p ON p.id_poi = a.id_poi "
               "WHERE p.nombre = 'Bar El Cairo'")[0]["id_actividad"]
    promociones = cliente.get(f"/itinerarios/{id_itinerario}/promociones", headers=entrar("ana@voyage.test")).json()
    assert list(promociones) == [str(cairo)]
    assert promociones[str(cairo)][0]["beneficio"] == "20% off"
    assert cliente.get(f"/itinerarios/{id_itinerario}/promociones", headers=entrar("pedro@voyage.test")).status_code == 404


def test_paso_1_detalle_de_la_promocion(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd, tipo_beneficio="Monto fijo", titulo_promo="$ 5.000 off",
                                    descripcion="Menú ejecutivo", porcentaje_descuento=None,
                                    monto_descuento=5000, compra_minima=20000)
    detalle = cliente.get(f"/promociones/{CUIT}/{id_promocion}", headers=entrar("ana@voyage.test")).json()
    assert detalle["beneficio"] == "$ 5.000 off"
    assert detalle["nombre_local"] == "Bar El Cairo"
    assert float(detalle["compra_minima"]) == 20000
    assert detalle["vigente"] is True
    assert detalle["codigo_pendiente"] is None


def test_paso_2_emite_codigo_pendiente(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    respuesta = pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion)
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert re.fullmatch(r"BAR-[A-HJ-NP-Z2-9]{6}", datos["codigo_temporal"])
    assert datos["ya_existia"] is False
    vencimiento = datetime.fromisoformat(datos["vencimiento"])
    assert timedelta(hours=23, minutes=59) < vencimiento - datetime.now() <= timedelta(hours=24)
    canje = bd("SELECT * FROM CANJES")[0]
    assert canje["estado_canje"] == "Pendiente"
    assert canje["cuit"] == CUIT


def test_2b_ya_tiene_un_codigo_pendiente(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    cabecera = entrar("ana@voyage.test")
    primero = pedir_codigo(cliente, cabecera, id_promocion).json()
    segundo = pedir_codigo(cliente, cabecera, id_promocion).json()
    assert segundo["ya_existia"] is True
    assert segundo["codigo_temporal"] == primero["codigo_temporal"]
    assert len(bd("SELECT * FROM CANJES")) == 1
    assert cliente.get(f"/promociones/{CUIT}/{id_promocion}", headers=cabecera).json()["codigo_pendiente"]["codigo_temporal"] == primero["codigo_temporal"]


def test_2a_sin_canjes_disponibles(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd, cantidad_max_canjes=1)
    assert pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).status_code == 200
    respuesta = pedir_codigo(cliente, entrar("pedro@voyage.test"), id_promocion)
    assert respuesta.status_code == 409
    assert respuesta.json()["detail"]["mensaje"] == "Sin canjes disponibles"


def test_2a_promocion_vencida(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    bd("UPDATE PROMOCIONES SET fecha_inicio = %s, fecha_fin = %s",
       (datetime.now().date() - timedelta(days=10), datetime.now().date() - timedelta(days=1)))
    respuesta = pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion)
    assert respuesta.json()["detail"]["mensaje"] == "Promoción vencida"
    assert bd("SELECT * FROM CANJES") == []


def test_promocion_oculta_o_inexistente(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    bd("UPDATE PROMOCIONES SET visible = FALSE")
    assert pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).status_code == 404
    assert cliente.get(f"/promociones/{CUIT}/999", headers=entrar("ana@voyage.test")).status_code == 404
    assert cliente.get(f"/promociones/cualquiera/1", headers=entrar("ana@voyage.test")).status_code == 422


def test_paso_3_el_comercio_valida_el_codigo(cliente, entrar, bd):
    cabecera_comercio, id_promocion = con_promocion(cliente, entrar, bd)
    codigo = pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).json()["codigo_temporal"]
    respuesta = cliente.post("/comercios/canjes/validar", headers=cabecera_comercio, json={"codigo": codigo.lower()})
    assert respuesta.status_code == 200
    assert respuesta.json()["resultado"] == "Código válido"
    assert respuesta.json()["beneficio"] == "20% off"
    assert bd("SELECT estado_canje FROM CANJES")[0]["estado_canje"] == "Utilizado"
    ultimos = cliente.get("/comercios/canjes", headers=cabecera_comercio).json()
    assert ultimos["canjes"][0]["estado"] == "Utilizado"


def test_3a_codigo_inexistente(cliente, entrar, bd):
    cabecera_comercio, id_promocion = con_promocion(cliente, entrar, bd)
    pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion)
    respuesta = cliente.post("/comercios/canjes/validar", headers=cabecera_comercio, json={"codigo": "BAR-NOEXIS"})
    assert respuesta.status_code == 404
    assert respuesta.json()["detail"]["mensaje"] == "Código inválido"
    assert cliente.post("/comercios/canjes/validar", headers=entrar("ana@voyage.test"), json={"codigo": "X"}).status_code == 403


def test_3b_codigo_ya_utilizado(cliente, entrar, bd):
    cabecera_comercio, id_promocion = con_promocion(cliente, entrar, bd)
    codigo = pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).json()["codigo_temporal"]
    cliente.post("/comercios/canjes/validar", headers=cabecera_comercio, json={"codigo": codigo})
    otra_vez = cliente.post("/comercios/canjes/validar", headers=cabecera_comercio, json={"codigo": codigo})
    assert otra_vez.status_code == 409
    assert otra_vez.json()["detail"]["mensaje"] == "Código ya utilizado"


def test_3c_codigo_vencido_queda_expirado(cliente, entrar, bd):
    cabecera_comercio, id_promocion = con_promocion(cliente, entrar, bd)
    cabecera_ana = entrar("ana@voyage.test")
    codigo = pedir_codigo(cliente, cabecera_ana, id_promocion).json()["codigo_temporal"]
    bd("UPDATE CANJES SET fecha = %s", (datetime.now() - timedelta(hours=25),))
    respuesta = cliente.post("/comercios/canjes/validar", headers=cabecera_comercio, json={"codigo": codigo})
    assert respuesta.status_code == 410
    assert respuesta.json()["detail"]["mensaje"] == "Código vencido"
    assert bd("SELECT estado_canje FROM CANJES")[0]["estado_canje"] == "Expirado"
    nuevo = pedir_codigo(cliente, cabecera_ana, id_promocion).json()
    assert nuevo["ya_existia"] is False
    assert nuevo["codigo_temporal"] != codigo


def test_limite_de_intentos_del_comercio(cliente, entrar, bd):
    cabecera_comercio, id_promocion = con_promocion(cliente, entrar, bd)
    codigo = pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).json()["codigo_temporal"]
    for i in range(20):
        cliente.post("/comercios/canjes/validar", headers=cabecera_comercio, json={"codigo": f"BAR-MAL{i:03d}"})
    bloqueado = cliente.post("/comercios/canjes/validar", headers=cabecera_comercio, json={"codigo": codigo})
    assert bloqueado.status_code == 429
    assert bd("SELECT estado_canje FROM CANJES")[0]["estado_canje"] == "Pendiente"


def test_comercio_sin_aprobar_no_valida(cliente, entrar, bd):
    respuesta = cliente.post("/comercios/canjes/validar", headers=entrar("carla@voyage.test"), json={"codigo": "BAR-ABCDEF"})
    assert respuesta.json()["detail"]["codigo"] == "comercio"