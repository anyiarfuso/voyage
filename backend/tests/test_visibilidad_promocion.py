from datetime import date, timedelta

from tests.test_canjes import con_promocion, pedir_codigo
from tests.test_comercios import CUIT
from tests.test_promociones import comercio_aprobado, promo

URL = "/comercios/promociones"


def crear(cliente, cabecera, **cambios):
    respuesta = cliente.post(URL, headers=cabecera, json=promo(**cambios))
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()["id_promocion"]


def visibilidad(cliente, cabecera, id_promocion, visible):
    return cliente.put(f"{URL}/{id_promocion}/visibilidad", headers=cabecera, json={"visible": visible})


def test_paso_1_lista_las_activas_con_canjes(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    codigo = pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).json()["codigo_temporal"]
    cliente.post("/comercios/canjes/validar", headers=cabecera, json={"codigo": codigo})
    datos = cliente.get(URL, headers=cabecera).json()
    assert datos["nombre_local"] == "Bar El Cairo"
    assert datos["cantidades"] == {"Activas": 1, "Pausadas": 0, "Vencidas": 0}
    fila = datos["promociones"][0]
    assert (fila["beneficio"], fila["titulo_promo"], fila["cantidad_canjes"], fila["cantidad_max_canjes"]) == (
        "20% off", "20% off en tu cena", 1, 200)
    assert fila["visible"] is True
    assert fila["puede_cambiar"] is True


def test_paso_2_ocultar_la_promocion(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    respuesta = visibilidad(cliente, cabecera, id_promocion, False)
    assert respuesta.status_code == 200
    assert respuesta.json()["visible"] is False
    assert bd("SELECT visible FROM PROMOCIONES")[0]["visible"] == 0
    assert pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).status_code == 404
    id_itinerario = bd("SELECT id_itinerario FROM ITINERARIOS")[0]["id_itinerario"]
    assert cliente.get(f"/itinerarios/{id_itinerario}/promociones", headers=entrar("ana@voyage.test")).json() == {}


def test_rn39_los_codigos_emitidos_se_siguen_canjeando(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    codigo = pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).json()["codigo_temporal"]
    visibilidad(cliente, cabecera, id_promocion, False)
    assert cliente.post("/comercios/canjes/validar", headers=cabecera, json={"codigo": codigo}).status_code == 200


def test_2a_volver_a_mostrarla(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    visibilidad(cliente, cabecera, id_promocion, False)
    respuesta = visibilidad(cliente, cabecera, id_promocion, True)
    assert respuesta.json()["mensaje"] == "La promoción vuelve a verse"
    assert pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).status_code == 200


def test_1a_pestanias_pausadas_y_vencidas(cliente, entrar, bd):
    cabecera, activa = con_promocion(cliente, entrar, bd)
    pausada = crear(cliente, cabecera, titulo_promo="2x1 en tragos")
    vencida = crear(cliente, cabecera, titulo_promo="Promo de invierno")
    bd("UPDATE PROMOCIONES SET estado = 'Pausada' WHERE id_promocion = %s", (pausada,))
    bd("UPDATE PROMOCIONES SET fecha_inicio = %s, fecha_fin = %s WHERE id_promocion = %s",
       (date.today() - timedelta(days=10), date.today() - timedelta(days=1), vencida))
    datos = cliente.get(URL, headers=cabecera, params={"filtro": "Pausadas"}).json()
    assert datos["cantidades"] == {"Activas": 1, "Pausadas": 1, "Vencidas": 1}
    assert [(p["titulo_promo"], p["puede_cambiar"]) for p in datos["promociones"]] == [("2x1 en tragos", False)]
    vencidas = cliente.get(URL, headers=cabecera, params={"filtro": "Vencidas"}).json()["promociones"]
    assert [p["titulo_promo"] for p in vencidas] == ["Promo de invierno"]
    assert bd("SELECT estado FROM PROMOCIONES WHERE id_promocion = %s", (vencida,))[0]["estado"] == "Finalizada"
    assert visibilidad(cliente, cabecera, pausada, True).json()["detail"]["codigo"] == "1.a"
    assert visibilidad(cliente, cabecera, vencida, False).json()["detail"]["codigo"] == "estado"
    assert len(bd("SELECT * FROM PROMOCIONES")) == 3


def test_programada_pasa_a_activa_cuando_empieza(cliente, entrar, bd):
    cabecera = comercio_aprobado(cliente, entrar, bd)
    id_promocion = crear(cliente, cabecera, fecha_inicio=(date.today() + timedelta(days=3)).isoformat())
    assert cliente.get(URL, headers=cabecera).json()["promociones"][0]["estado"] == "Programada"
    assert visibilidad(cliente, cabecera, id_promocion, False).status_code == 200
    bd("UPDATE PROMOCIONES SET fecha_inicio = %s", (date.today(),))
    assert cliente.get(URL, headers=cabecera).json()["promociones"][0]["estado"] == "Activa"


def test_solo_las_promociones_del_propio_comercio(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    assert visibilidad(cliente, cabecera, 999, False).status_code == 404
    assert visibilidad(cliente, entrar("ana@voyage.test"), id_promocion, False).status_code == 403
    assert bd("SELECT visible FROM PROMOCIONES")[0]["visible"] == 1


def test_datos_invalidos(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    assert cliente.put(f"{URL}/{id_promocion}/visibilidad", headers=cabecera, json={"visible": "no"}).status_code == 422
    assert cliente.get(URL, headers=cabecera, params={"filtro": "Todas"}).status_code == 400


def test_comercio_sin_aprobar(cliente, entrar, bd):
    respuesta = cliente.get(URL, headers=entrar("carla@voyage.test"))
    assert respuesta.json()["detail"]["codigo"] == "comercio"

    

def test_paginas_de_a_10(cliente, entrar, bd):
    cabecera, _ = con_promocion(cliente, entrar, bd)
    for i in range(12):
        crear(cliente, cabecera, titulo_promo=f"Promo {i:02d}")
    primera = cliente.get(URL, headers=cabecera).json()
    assert (primera["total"], primera["paginas"], primera["pagina"], len(primera["promociones"])) == (13, 2, 1, 10)
    segunda = cliente.get(URL, headers=cabecera, params={"pagina": 2}).json()
    assert len(segunda["promociones"]) == 3
    ids = {p["id_promocion"] for p in primera["promociones"]} | {p["id_promocion"] for p in segunda["promociones"]}
    assert len(ids) == 13
    assert cliente.get(URL, headers=cabecera, params={"pagina": 99}).json()["pagina"] == 2
    assert cliente.get(URL, headers=cabecera, params={"pagina": 0}).status_code == 422