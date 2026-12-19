from app import config

CUIT = "30-51234567-7"
OTRO_CUIT = "30-70000001-6"


def id_local(bd, nombre="Bar El Cairo"):
    return bd("SELECT id_poi FROM PUNTO_DE_INTERES WHERE nombre = %s", (nombre,))[0]["id_poi"]


def solicitud(bd, **cambios):
    categoria = bd("SELECT id_categoria_com FROM CATEGORIAS_COMERCIO WHERE nombre_categoria_com = 'Gastronomía'")[0]["id_categoria_com"]
    plan = bd("SELECT id_plan FROM PLANES WHERE destinatario = 'Comercio'")[0]["id_plan"]
    datos = {
        "id_poi": id_local(bd),
        "cuit": CUIT,
        "razon_social": "El Cairo  S.A.",
        "condicion_iva": "Responsable inscripto",
        "domicilio_fiscal": "Santa Fe 1102, Rosario",
        "mail_facturacion": "Facturas@ElCairo.test",
        "telefono": "3414445566",
        "id_categoria_com": categoria,
        "id_plan": plan,
        "acepta_contrato": True,
    }
    return {**datos, **cambios}


def test_buscar_locales_solo_para_comercios(cliente, entrar):
    locales = cliente.get("/comercios/locales", params={"texto": "cairo"}, headers=entrar("carla@voyage.test")).json()
    assert [l["nombre"] for l in locales] == ["Bar El Cairo"]
    assert locales[0]["nombre_categoria"] == "Gastronomía"
    assert cliente.get("/comercios/locales", params={"texto": "cairo"}, headers=entrar("ana@voyage.test")).status_code == 403


def test_buscar_con_comodines_no_trae_todo(cliente, entrar):
    assert cliente.get("/comercios/locales", params={"texto": "%%"}, headers=entrar("carla@voyage.test")).json() == []


def test_seleccionar_local_trae_categorias_y_planes(cliente, entrar, bd):
    formulario = cliente.get(f"/comercios/locales/{id_local(bd)}", headers=entrar("carla@voyage.test")).json()
    assert formulario["local"]["nombre"] == "Bar El Cairo"
    assert len(formulario["categorias_comerciales"]) == 7
    assert formulario["planes_comerciales"][0]["nombre"] == "Plan Comercio Aliado"


def test_alta_aprobada_registra_comercio_suscripcion_y_pago(cliente, entrar, bd):
    respuesta = cliente.post("/comercios/alta", headers=entrar("carla@voyage.test"), json=solicitud(bd))
    assert respuesta.status_code == 200
    assert respuesta.json()["mensaje"] == "Solicitud enviada a revisión"
    comercio = bd("SELECT * FROM COMERCIOS_ALIADOS")[0]
    assert comercio["cuit"] == CUIT
    assert comercio["razon_social"] == "El Cairo S.A."
    assert comercio["mail_facturacion"] == "facturas@elcairo.test"
    assert comercio["estado_solicitud"] == "Pendiente de revisión"
    assert comercio["fecha_aceptacion_contrato"] is not None
    assert bd("SELECT estado FROM SUSCRIPCION_COMERCIO")[0]["estado"] == "Pendiente"
    pago = bd("SELECT estado_pago, importe FROM PAGO_COMERCIO")[0]
    assert pago["estado_pago"] == "Aprobado"
    assert float(pago["importe"]) == 45.0


def test_1b_local_ya_vinculado(cliente, entrar, bd):
    cliente.post("/comercios/alta", headers=entrar("carla@voyage.test"), json=solicitud(bd))
    bd("INSERT INTO USUARIOS (nombre_completo, contrasenia, mail, estado_usuario, rol) "
       "SELECT 'Otro Comercio', contrasenia, 'otro@voyage.test', 'Activo', 'Comercio' FROM USUARIOS WHERE mail = 'carla@voyage.test'")
    respuesta = cliente.get(f"/comercios/locales/{id_local(bd)}", headers=entrar("otro@voyage.test"))
    assert respuesta.status_code == 409
    assert respuesta.json()["detail"]["codigo"] == "1.b"


def test_no_puede_dar_de_alta_dos_comercios(cliente, entrar, bd):
    cabecera = entrar("carla@voyage.test")
    cliente.post("/comercios/alta", headers=cabecera, json=solicitud(bd))
    respuesta = cliente.post("/comercios/alta", headers=cabecera, json=solicitud(bd, id_poi=id_local(bd, "Museo Castagnino"), cuit=OTRO_CUIT))
    assert respuesta.status_code == 409
    assert len(bd("SELECT * FROM COMERCIOS_ALIADOS")) == 1


def test_2a_cuit_invalido(cliente, entrar, bd):
    respuesta = cliente.post("/comercios/alta", headers=entrar("carla@voyage.test"), json=solicitud(bd, cuit="30-51234567-9"))
    assert respuesta.json()["detail"] == {"codigo": "2.a", "mensaje": "CUIT inválido", "opciones": None}


def test_2a_cuit_ya_registrado(cliente, entrar, bd):
    cliente.post("/comercios/alta", headers=entrar("carla@voyage.test"), json=solicitud(bd))
    bd("INSERT INTO USUARIOS (nombre_completo, contrasenia, mail, estado_usuario, rol) "
       "SELECT 'Otro Comercio', contrasenia, 'otro@voyage.test', 'Activo', 'Comercio' FROM USUARIOS WHERE mail = 'carla@voyage.test'")
    respuesta = cliente.post("/comercios/alta", headers=entrar("otro@voyage.test"),
                             json=solicitud(bd, id_poi=id_local(bd, "Museo Castagnino"), cuit="30512345677"))
    assert respuesta.json()["detail"]["mensaje"] == "CUIT ya registrado"


def test_2b_sin_aceptar_contrato(cliente, entrar, bd):
    respuesta = cliente.post("/comercios/alta", headers=entrar("carla@voyage.test"), json=solicitud(bd, acepta_contrato=False))
    assert respuesta.json()["detail"]["codigo"] == "2.b"
    assert bd("SELECT * FROM COMERCIOS_ALIADOS") == []


def test_2c_datos_obligatorios_y_correo(cliente, entrar, bd):
    cabecera = entrar("carla@voyage.test")
    vacio = cliente.post("/comercios/alta", headers=cabecera, json=solicitud(bd, razon_social="   ", domicilio_fiscal=""))
    correo = cliente.post("/comercios/alta", headers=cabecera, json=solicitud(bd, mail_facturacion="sin-arroba"))
    assert vacio.json()["detail"]["mensaje"] == "Datos obligatorios incompletos"
    assert vacio.json()["detail"]["opciones"] == ["Razón social", "Domicilio fiscal"]
    assert correo.json()["detail"]["mensaje"] == "Formato de correo inválido"
    assert correo.json()["detail"]["opciones"] == ["Correo para facturas"]


def test_4a_pago_rechazado_no_registra_nada(cliente, entrar, bd, monkeypatch):
    monkeypatch.setattr(config, "PAGO_SIMULADO", "Rechazado")
    respuesta = cliente.post("/comercios/alta", headers=entrar("carla@voyage.test"), json=solicitud(bd))
    assert respuesta.status_code == 402
    assert respuesta.json()["detail"]["codigo"] == "4.a"
    assert bd("SELECT * FROM COMERCIOS_ALIADOS") == []


def test_4b_pago_pendiente(cliente, entrar, bd, monkeypatch):
    monkeypatch.setattr(config, "PAGO_SIMULADO", "Pendiente")
    respuesta = cliente.post("/comercios/alta", headers=entrar("carla@voyage.test"), json=solicitud(bd))
    assert respuesta.json()["estado_pago"] == "Pendiente"
    assert bd("SELECT estado_pago FROM PAGO_COMERCIO")[0]["estado_pago"] == "Pendiente"