from datetime import datetime, timedelta

ANDRES = "andres@voyage.test"


def dentro_de(**tiempo):
    return (datetime.now() + timedelta(**tiempo)).strftime("%Y-%m-%dT%H:%M")


def publicar(cliente, cabecera, mensaje="El sábado de 2 a 4 h Voyage va a estar en mantenimiento", **tiempo):
    return cliente.post("/admin/mantenimiento", headers=cabecera, json={"mensaje": mensaje, "hasta": dentro_de(**(tiempo or {"days": 2}))})


def test_sin_aviso_publicado(cliente):
    assert cliente.get("/mantenimiento").json() == {"aviso": None}


def test_solo_el_administrador_publica(cliente, entrar):
    assert publicar(cliente, {}).status_code == 401
    assert publicar(cliente, entrar("ana@voyage.test")).status_code == 403
    assert publicar(cliente, entrar("carla@voyage.test")).status_code == 403
    assert cliente.get("/admin/mantenimiento", headers=entrar("ana@voyage.test")).status_code == 403


def test_publicar_lo_muestra_a_todos_y_queda_en_auditoria(cliente, entrar, bd):
    cabecera = entrar(ANDRES)
    respuesta = publicar(cliente, cabecera, mensaje="  El sábado   de 2 a 4 h\nVoyage va a estar en mantenimiento ")
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["vigente"]["creado_por"] == "Andrés Administrador"
    aviso = cliente.get("/mantenimiento").json()["aviso"]
    assert aviso["mensaje"] == "El sábado de 2 a 4 h Voyage va a estar en mantenimiento"
    assert " a las " in aviso["hasta_texto"]
    registro = bd("SELECT categoria, detalle FROM AUDITORIA_ADMIN WHERE categoria = 'Mantenimiento'")
    assert len(registro) == 1
    assert registro[0]["detalle"].startswith("Publicó el aviso «El sábado")


def test_no_se_publican_dos_a_la_vez(cliente, entrar):
    cabecera = entrar(ANDRES)
    assert publicar(cliente, cabecera).status_code == 200
    respuesta = publicar(cliente, cabecera)
    assert respuesta.status_code == 409
    assert respuesta.json()["detail"]["codigo"] == "vigente"


def test_validaciones(cliente, entrar):
    cabecera = entrar(ANDRES)
    assert publicar(cliente, cabecera, mensaje="corto").json()["detail"]["codigo"] == "mensaje"
    assert publicar(cliente, cabecera, mensaje=" \n\t ").status_code == 400
    assert publicar(cliente, cabecera, mensaje="x" * 201).status_code == 422
    assert publicar(cliente, cabecera, minutes=3).json()["detail"]["codigo"] == "hasta"
    assert publicar(cliente, cabecera, hours=-2).json()["detail"]["codigo"] == "hasta"
    assert publicar(cliente, cabecera, days=31).json()["detail"]["codigo"] == "hasta"
    assert cliente.post("/admin/mantenimiento", headers=cabecera, json={"mensaje": "Mantenimiento programado", "hasta": "mañana"}).status_code == 422


def test_quitar_lo_oculta_sin_borrarlo(cliente, entrar, bd):
    cabecera = entrar(ANDRES)
    id_aviso = publicar(cliente, cabecera).json()["vigente"]["id_aviso"]
    respuesta = cliente.post(f"/admin/mantenimiento/{id_aviso}/quitar", headers=cabecera)
    assert respuesta.status_code == 200
    assert respuesta.json()["historial"][0]["estado"] == "Quitado"
    assert respuesta.json()["historial"][0]["quitado_por"] == "Andrés Administrador"
    assert cliente.get("/mantenimiento").json() == {"aviso": None}
    assert len(bd("SELECT id_aviso FROM AVISOS_MANTENIMIENTO")) == 1
    assert cliente.post(f"/admin/mantenimiento/{id_aviso}/quitar", headers=cabecera).status_code == 404
    assert publicar(cliente, cabecera).status_code == 200


def test_cuando_vence_deja_de_mostrarse(cliente, entrar, bd):
    cabecera = entrar(ANDRES)
    publicar(cliente, cabecera)
    bd("UPDATE AVISOS_MANTENIMIENTO SET hasta = %s", (datetime.now() - timedelta(minutes=1),))
    assert cliente.get("/mantenimiento").json() == {"aviso": None}
    assert cliente.get("/admin/mantenimiento", headers=cabecera).json()["historial"][0]["estado"] == "Terminado"
    assert publicar(cliente, cabecera).status_code == 200