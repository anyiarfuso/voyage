from datetime import datetime, timedelta

from tests.test_canjes import con_promocion, pedir_codigo


def validar(cliente, cabecera, codigo):
    return cliente.post("/comercios/canjes/validar", headers=cabecera, json={"codigo": codigo})


def test_detalle_de_la_promocion_con_canjes(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    usado = pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).json()["codigo_temporal"]
    validar(cliente, cabecera, usado)
    pedir_codigo(cliente, entrar("pedro@voyage.test"), id_promocion)
    vencido = pedir_codigo(cliente, entrar("sofia@voyage.test"), id_promocion).json()["codigo_temporal"]
    bd("UPDATE CANJES SET fecha = %s WHERE codigo_temporal = %s", (datetime.now() - timedelta(hours=30), vencido))
    detalle = cliente.get(f"/comercios/promociones/{id_promocion}/detalle", headers=cabecera).json()
    assert detalle["titulo_promo"] == "20% off en tu cena"
    assert detalle["beneficio"] == "20% off"
    assert detalle["canjes"] == {"Utilizado": 1, "Pendiente": 1, "Expirado": 1}
    assert len(detalle["ultimos_canjes"]) == 3
    assert cliente.get("/comercios/promociones/999/detalle", headers=cabecera).status_code == 404


def test_buscar_promociones_y_codigos(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    codigo = pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion).json()["codigo_temporal"]
    por_titulo = cliente.get("/comercios/buscar", headers=cabecera, params={"texto": "cena"}).json()
    assert [p["titulo_promo"] for p in por_titulo["promociones"]] == ["20% off en tu cena"]
    por_codigo = cliente.get("/comercios/buscar", headers=cabecera, params={"texto": codigo[-4:].lower()}).json()
    assert [c["codigo_temporal"] for c in por_codigo["canjes"]] == [codigo]
    assert por_codigo["canjes"][0]["estado"] == "Pendiente"
    corto = cliente.get("/comercios/buscar", headers=cabecera, params={"texto": "c"}).json()
    assert corto == {"promociones": [], "canjes": []}
    comodin = cliente.get("/comercios/buscar", headers=cabecera, params={"texto": "%%"}).json()
    assert comodin == {"promociones": [], "canjes": []}


def test_canjes_del_periodo(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    for mail in ("ana@voyage.test", "pedro@voyage.test"):
        validar(cliente, cabecera, pedir_codigo(cliente, entrar(mail), id_promocion).json()["codigo_temporal"])
    pedir_codigo(cliente, entrar("sofia@voyage.test"), id_promocion)
    resumen = cliente.get("/comercios/canjes/resumen", headers=cabecera, params={"periodo": "Hoy"}).json()
    assert resumen["nombre_local"] == "Bar El Cairo"
    assert resumen["canjes_periodo"] == 2
    assert resumen["variacion"] is None
    assert resumen["comparado_con"] == "vs. ayer"
    assert resumen["sin_usar"] == 1
    assert resumen["expirados_periodo"] == 0
    assert [c["estado"] for c in resumen["canjes"]].count("Utilizado") == 2
    bd("UPDATE CANJES SET fecha = %s WHERE estado_canje = 'Utilizado' LIMIT 1", (datetime.now() - timedelta(days=1),))
    hoy = cliente.get("/comercios/canjes/resumen", headers=cabecera, params={"periodo": "Hoy"}).json()
    assert (hoy["canjes_periodo"], hoy["variacion"]) == (1, 0)
    assert cliente.get("/comercios/canjes/resumen", headers=cabecera, params={"periodo": "Mes"}).json()["comparado_con"].startswith("vs. ")
    assert cliente.get("/comercios/canjes/resumen", headers=cabecera, params={"periodo": "Año"}).status_code == 400


def test_solo_comercios_aprobados(cliente, entrar, bd):
    con_promocion(cliente, entrar, bd)
    for url in ("/comercios/promociones/1/detalle", "/comercios/buscar?texto=cena", "/comercios/canjes/resumen"):
        assert cliente.get(url, headers=entrar("ana@voyage.test")).status_code == 403



def test_canjes_filtrados_por_estado_y_paginados(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    id_ana = bd("SELECT id_usuario FROM USUARIOS WHERE mail = 'ana@voyage.test'")[0]["id_usuario"]
    cuit = bd("SELECT cuit FROM PROMOCIONES")[0]["cuit"]
    for i in range(13):
        bd("INSERT INTO CANJES (codigo_temporal, estado_canje, fecha, cuit, id_promocion, id_usuario) VALUES (%s, %s, %s, %s, %s, %s)",
           (f"BAR-T{i:05d}", "Utilizado" if i < 12 else "Pendiente", datetime.now() - timedelta(minutes=i + 1), cuit, id_promocion, id_ana))
    url = "/comercios/canjes/resumen"
    todos = cliente.get(url, headers=cabecera).json()
    assert (todos["total"], todos["paginas"], len(todos["canjes"])) == (13, 2, 10)
    segunda = cliente.get(url, headers=cabecera, params={"pagina": 2}).json()
    assert len(segunda["canjes"]) == 3
    usados = cliente.get(url, headers=cabecera, params={"estado": "Utilizado", "pagina": 2}).json()
    assert usados["total"] == 12
    assert all(c["estado"] == "Utilizado" for c in usados["canjes"])
    pendientes = cliente.get(url, headers=cabecera, params={"estado": "Pendiente"}).json()
    assert [c["codigo_temporal"] for c in pendientes["canjes"]] == ["BAR-T00012"]
    assert cliente.get(url, headers=cabecera, params={"estado": "Otro"}).status_code == 400