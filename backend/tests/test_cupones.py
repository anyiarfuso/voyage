from tests.test_canjes import con_promocion, pedir_codigo


def test_disponibles_segun_mis_itinerarios(cliente, entrar, bd):
    con_promocion(cliente, entrar, bd)
    datos = cliente.get("/cupones", headers=entrar("ana@voyage.test")).json()
    assert [(c["beneficio"], c["nombre_local"]) for c in datos["disponibles"]] == [("20% off", "Bar El Cairo")]
    cupon = datos["disponibles"][0]
    assert cupon["en_itinerario"].startswith("Día 1 · ")
    assert cupon["codigo_pendiente"] is None
    assert cliente.get("/cupones", headers=entrar("pedro@voyage.test")).json()["disponibles"] == []


def test_muestra_el_codigo_pendiente(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    codigo = pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).json()["codigo_temporal"]
    cupon = cliente.get("/cupones", headers=entrar("ana@voyage.test")).json()["disponibles"][0]
    assert cupon["codigo_pendiente"]["codigo_temporal"] == codigo


def test_promo_oculta_o_itinerario_no_confirmado_no_aparece(cliente, entrar, bd):
    con_promocion(cliente, entrar, bd)
    bd("UPDATE PROMOCIONES SET visible = FALSE")
    assert cliente.get("/cupones", headers=entrar("ana@voyage.test")).json()["disponibles"] == []
    bd("UPDATE PROMOCIONES SET visible = TRUE")
    bd("UPDATE ITINERARIOS SET estado = 'Pendiente'")
    assert cliente.get("/cupones", headers=entrar("ana@voyage.test")).json()["disponibles"] == []


def test_usados_con_paginado(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    codigo = pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).json()["codigo_temporal"]
    cliente.post("/comercios/canjes/validar", headers=cabecera, json={"codigo": codigo})
    datos = cliente.get("/cupones", headers=entrar("ana@voyage.test")).json()
    assert datos["usados"]["total"] == 1
    assert datos["usados"]["cupones"][0]["codigo_temporal"] == codigo
    assert datos["disponibles"][0]["codigo_pendiente"] is None


def test_solo_viajeros(cliente, entrar, bd):
    assert cliente.get("/cupones", headers=entrar("carla@voyage.test")).status_code == 403
    assert cliente.get("/cupones").status_code == 401