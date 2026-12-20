from datetime import date

from tests.test_unirse_viaje import crear_grupo


def grupo_de_tres(cliente, entrar, bd):
    grupo = crear_grupo(cliente, entrar, bd)
    for mail in ("ana@voyage.test", "sofia@voyage.test"):
        cliente.post("/viajes/unirse", headers=entrar(mail), json={"codigo": grupo["codigo_invitacion"]})
    ids = {f["mail"]: f["id_usuario"] for f in bd("SELECT id_usuario, mail FROM USUARIOS")}
    return grupo["id_grupo"], ids


def gasto(ids, **cambios):
    datos = {
        "monto": "90000",
        "descripcion": "Cena en Pichincha",
        "categoria": "Comida",
        "id_pagador": ids["pedro@voyage.test"],
        "modo": "Igual",
        "participantes": [{"id_usuario": ids[m]} for m in ("pedro@voyage.test", "ana@voyage.test", "sofia@voyage.test")],
    }
    return {**datos, **cambios}


def test_paso_1_resumen_vacio(cliente, entrar, bd):
    id_grupo, _ = grupo_de_tres(cliente, entrar, bd)
    resumen = cliente.get(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test")).json()
    assert resumen["nombre_grupo"] == "Rosario con amigas"
    assert resumen["total_gastado"] == 0
    assert resumen["saldo"] == 0
    assert resumen["gastos"] == []


def test_paso_2_formulario_con_categorias_e_integrantes(cliente, entrar, bd):
    id_grupo, _ = grupo_de_tres(cliente, entrar, bd)
    formulario = cliente.get(f"/grupos/{id_grupo}/gastos/formulario", headers=entrar("ana@voyage.test")).json()
    assert formulario["categorias"] == ["Comida", "Alojamiento", "Transporte", "Otro"]
    assert [i["nombre_completo"] for i in formulario["integrantes"]] == ["Pedro Premium", "Ana Básica", "Sofía Prueba"]


def test_paso_4_division_igual_y_saldos(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    respuesta = cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test"), json=gasto(ids))
    assert respuesta.status_code == 200
    resumen = respuesta.json()
    assert resumen["total_gastado"] == 90000
    assert resumen["gasto_por_persona"] == 30000
    assert resumen["saldo"] == -30000
    assert resumen["gastos"][0]["pagador"] == "Pedro Premium"
    assert resumen["gastos"][0]["cantidad_participantes"] == 3
    fila = bd("SELECT * FROM GASTOS")[0]
    assert fila["fecha"] == date.today()
    assert fila["id_usuario_pagador"] == ids["pedro@voyage.test"]
    assert sorted(float(p["monto_asignado"]) for p in bd("SELECT * FROM GASTO_PARTICIPANTE")) == [30000, 30000, 30000]
    assert cliente.get(f"/grupos/{id_grupo}/gastos", headers=entrar("pedro@voyage.test")).json()["saldo"] == 60000


def test_division_igual_reparte_los_centavos(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test"), json=gasto(ids, monto="100"))
    montos = sorted(float(p["monto_asignado"]) for p in bd("SELECT * FROM GASTO_PARTICIPANTE"))
    assert montos == [33.33, 33.33, 33.34]


def test_1a_filtro_mios(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cabecera = entrar("ana@voyage.test")
    cliente.post(f"/grupos/{id_grupo}/gastos", headers=cabecera, json=gasto(ids))
    sin_ana = [{"id_usuario": ids["pedro@voyage.test"]}, {"id_usuario": ids["sofia@voyage.test"]}]
    cliente.post(f"/grupos/{id_grupo}/gastos", headers=cabecera, json=gasto(ids, descripcion="Nafta", participantes=sin_ana))
    assert len(cliente.get(f"/grupos/{id_grupo}/gastos", headers=cabecera).json()["gastos"]) == 2
    mios = cliente.get(f"/grupos/{id_grupo}/gastos", headers=cabecera, params={"filtro": "Míos"}).json()
    assert [g["descripcion"] for g in mios["gastos"]] == ["Cena en Pichincha"]
    assert mios["total_gastado"] == 180000


def test_3a_division_por_montos(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    participantes = [
        {"id_usuario": ids["pedro@voyage.test"], "monto_asignado": "50000"},
        {"id_usuario": ids["ana@voyage.test"], "monto_asignado": "40000"},
    ]
    resumen = cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test"),
                           json=gasto(ids, modo="Montos", participantes=participantes)).json()
    assert resumen["saldo"] == -40000


def test_4a_datos_obligatorios(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    respuesta = cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test"),
                             json=gasto(ids, monto=None, descripcion="  ", participantes=[]))
    assert respuesta.status_code == 400
    assert respuesta.json()["detail"] == {
        "codigo": "4.a", "mensaje": "Datos obligatorios incompletos", "opciones": ["monto", "descripción", "participantes"],
    }
    assert bd("SELECT * FROM GASTOS") == []


def test_4b_monto_no_mayor_a_cero(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    for monto in ("0", "-500"):
        respuesta = cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test"), json=gasto(ids, monto=monto))
        assert respuesta.json()["detail"]["mensaje"] == "El monto debe ser mayor a cero"
    assert bd("SELECT * FROM GASTOS") == []


def test_4c_la_suma_no_coincide(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    participantes = [
        {"id_usuario": ids["pedro@voyage.test"], "monto_asignado": "50000"},
        {"id_usuario": ids["ana@voyage.test"], "monto_asignado": "30000"},
    ]
    respuesta = cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test"),
                             json=gasto(ids, modo="Montos", participantes=participantes))
    detalle = respuesta.json()["detail"]
    assert detalle["mensaje"] == "La suma de los montos no coincide con el total"
    assert detalle["opciones"]["diferencia"] == 10000
    assert bd("SELECT * FROM GASTOS") == []


def test_solo_integrantes_del_grupo(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    assert cliente.get(f"/grupos/{id_grupo}/gastos", headers=entrar("victor@voyage.test")).status_code == 404
    assert cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("victor@voyage.test"), json=gasto(ids)).status_code == 404
    afuera = [{"id_usuario": ids["victor@voyage.test"]}]
    respuesta = cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test"), json=gasto(ids, participantes=afuera))
    assert respuesta.json()["detail"]["codigo"] == "integrante"
    respuesta = cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test"),
                             json=gasto(ids, id_pagador=ids["victor@voyage.test"]))
    assert respuesta.json()["detail"]["codigo"] == "integrante"
    assert bd("SELECT * FROM GASTOS") == []


def test_datos_invalidos(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cabecera = entrar("ana@voyage.test")
    assert cliente.post(f"/grupos/{id_grupo}/gastos", headers=cabecera, json=gasto(ids, categoria="Actividad")).json()["detail"]["codigo"] == "categoria"
    assert cliente.post(f"/grupos/{id_grupo}/gastos", headers=cabecera, json=gasto(ids, monto="10.555")).status_code == 422
    repetidos = [{"id_usuario": ids["ana@voyage.test"]}, {"id_usuario": ids["ana@voyage.test"]}]
    assert cliente.post(f"/grupos/{id_grupo}/gastos", headers=cabecera, json=gasto(ids, participantes=repetidos)).json()["detail"]["codigo"] == "integrante"
    assert cliente.get(f"/grupos/{id_grupo}/gastos", headers=cabecera, params={"filtro": "x"}).status_code == 400
    assert bd("SELECT * FROM GASTOS") == []