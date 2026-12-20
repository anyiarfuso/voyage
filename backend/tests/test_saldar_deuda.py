from tests.test_gastos import gasto, grupo_de_tres


def cargar(cliente, entrar, id_grupo, ids, **cambios):
    respuesta = cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test"), json=gasto(ids, **cambios))
    assert respuesta.status_code == 200, respuesta.text


def cuentas(cliente, entrar, id_grupo, mail="ana@voyage.test"):
    return cliente.get(f"/grupos/{id_grupo}/cuentas", headers=entrar(mail))


def test_paso_1_balances_y_pagos_para_quedar_a_mano(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cargar(cliente, entrar, id_grupo, ids)
    cargar(cliente, entrar, id_grupo, ids, monto="30000", descripcion="Nafta", id_pagador=ids["sofia@voyage.test"])
    respuesta = cuentas(cliente, entrar, id_grupo)
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["a_mano"] is False
    balances = {i["nombre_completo"]: (i["total_pagado"], i["balance"]) for i in datos["integrantes"]}
    assert balances == {"Pedro Premium": (90000, 50000), "Sofía Prueba": (30000, -10000), "Ana Básica": (0, -40000)}
    assert [i["es_vos"] for i in datos["integrantes"]] == [False, False, True]
    pagos = [(p["deudor"], p["acreedor"], p["monto"], p["estado"]) for p in datos["pagos"]]
    assert pagos == [("Ana Básica", "Pedro Premium", 40000, "Pendiente"), ("Sofía Prueba", "Pedro Premium", 10000, "Pendiente")]
    assert len(bd("SELECT * FROM LIQUIDACIONES WHERE estado = 'Pendiente'")) == 2


def test_volver_a_entrar_no_duplica_los_pagos(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cargar(cliente, entrar, id_grupo, ids)
    cuentas(cliente, entrar, id_grupo)
    cuentas(cliente, entrar, id_grupo, "pedro@voyage.test")
    assert len(bd("SELECT * FROM LIQUIDACIONES")) == 2


def test_nuevo_gasto_recalcula_sin_borrar(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cargar(cliente, entrar, id_grupo, ids)
    cuentas(cliente, entrar, id_grupo)
    cargar(cliente, entrar, id_grupo, ids, monto="60000", descripcion="Hotel", id_pagador=ids["ana@voyage.test"])
    datos = cuentas(cliente, entrar, id_grupo).json()
    pagos = [(p["deudor"], p["acreedor"], p["monto"]) for p in datos["pagos"]]
    assert pagos == [("Sofía Prueba", "Pedro Premium", 40000), ("Sofía Prueba", "Ana Básica", 10000)]
    filas = bd("SELECT * FROM LIQUIDACIONES")
    assert len(filas) == 2


def test_1a_el_grupo_esta_a_mano(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    datos = cuentas(cliente, entrar, id_grupo).json()
    assert datos["a_mano"] is True
    assert datos["mensaje"] == "El grupo está a mano"
    assert datos["pagos"] == []
    solo_pedro = [{"id_usuario": ids["pedro@voyage.test"]}]
    cargar(cliente, entrar, id_grupo, ids, participantes=solo_pedro)
    assert cuentas(cliente, entrar, id_grupo).json()["a_mano"] is True


def test_paso_2_el_acreedor_marca_el_pago(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cargar(cliente, entrar, id_grupo, ids)
    pagos = cuentas(cliente, entrar, id_grupo, "pedro@voyage.test").json()["pagos"]
    assert all(p["puedo_marcar"] for p in pagos)
    de_ana = next(p for p in pagos if p["deudor"] == "Ana Básica")
    respuesta = cliente.post(f"/grupos/{id_grupo}/cuentas/{de_ana['id_liquidacion']}/pagado", headers=entrar("pedro@voyage.test"))
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["pendientes"] == 1
    assert [p["estado"] for p in datos["pagos"]] == ["Pendiente", "Pagado"]
    fila = bd("SELECT * FROM LIQUIDACIONES WHERE id_liquidacion = %s", (de_ana["id_liquidacion"],))[0]
    assert fila["estado"] == "Pagado"
    assert fila["fecha_pago"] is not None
    otra_vez = cliente.post(f"/grupos/{id_grupo}/cuentas/{de_ana['id_liquidacion']}/pagado", headers=entrar("pedro@voyage.test"))
    assert otra_vez.status_code == 409


def test_pagos_hechos_se_respetan_al_recalcular(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cargar(cliente, entrar, id_grupo, ids)
    for p in cuentas(cliente, entrar, id_grupo, "pedro@voyage.test").json()["pagos"]:
        cliente.post(f"/grupos/{id_grupo}/cuentas/{p['id_liquidacion']}/pagado", headers=entrar("pedro@voyage.test"))
    assert cuentas(cliente, entrar, id_grupo).json()["a_mano"] is True
    cargar(cliente, entrar, id_grupo, ids, monto="9000", descripcion="Helado", id_pagador=ids["ana@voyage.test"])
    datos = cuentas(cliente, entrar, id_grupo).json()
    pendientes = [(p["deudor"], p["acreedor"], p["monto"]) for p in datos["pagos"] if p["estado"] == "Pendiente"]
    assert sorted(pendientes) == [("Pedro Premium", "Ana Básica", 3000), ("Sofía Prueba", "Ana Básica", 3000)]
    assert len([p for p in datos["pagos"] if p["estado"] == "Pagado"]) == 2


def test_rn32_solo_el_acreedor_puede_marcar(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cargar(cliente, entrar, id_grupo, ids)
    pagos = cuentas(cliente, entrar, id_grupo).json()["pagos"]
    assert not any(p["puedo_marcar"] for p in pagos)
    id_liquidacion = pagos[0]["id_liquidacion"]
    for mail in ("ana@voyage.test", "sofia@voyage.test"):
        respuesta = cliente.post(f"/grupos/{id_grupo}/cuentas/{id_liquidacion}/pagado", headers=entrar(mail))
        assert respuesta.status_code == 403
    assert bd("SELECT * FROM LIQUIDACIONES WHERE estado = 'Pagado'") == []


def test_solo_integrantes_y_pagos_del_grupo(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cargar(cliente, entrar, id_grupo, ids)
    id_liquidacion = cuentas(cliente, entrar, id_grupo).json()["pagos"][0]["id_liquidacion"]
    assert cuentas(cliente, entrar, id_grupo, "victor@voyage.test").status_code == 404
    assert cliente.post(f"/grupos/{id_grupo}/cuentas/{id_liquidacion}/pagado", headers=entrar("victor@voyage.test")).status_code == 404
    assert cliente.post(f"/grupos/{id_grupo}/cuentas/99999/pagado", headers=entrar("pedro@voyage.test")).status_code == 404