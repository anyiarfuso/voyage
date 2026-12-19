from datetime import date, timedelta

from tests.test_comercios import CUIT
from tests.test_solicitudes import pedir_alta

HOY = date.today()
FIN = HOY + timedelta(days=30)


def comercio_aprobado(cliente, entrar, bd):
    pedir_alta(cliente, entrar, bd)
    cliente.post(f"/admin/solicitudes/{CUIT}/aprobar", headers=entrar("andres@voyage.test"))
    return entrar("carla@voyage.test")


def promo(**cambios):
    datos = {
        "tipo_beneficio": "Porcentaje",
        "titulo_promo": "20% off en tu cena",
        "descripcion": "Válido de lunes a jueves desde las 20 h",
        "porcentaje_descuento": 20,
        "fecha_inicio": HOY.isoformat(),
        "fecha_fin": FIN.isoformat(),
        "cantidad_max_canjes": 200,
    }
    return {**datos, **cambios}


def test_formulario_con_tipos_y_porcentajes(cliente, entrar, bd):
    cabecera = comercio_aprobado(cliente, entrar, bd)
    formulario = cliente.get("/comercios/promociones/formulario", headers=cabecera).json()
    assert formulario["tipos_beneficio"] == ["Porcentaje", "2x1", "Monto fijo"]
    assert formulario["porcentajes_sugeridos"] == [10, 15, 20, 25]
    assert formulario["nombre_local"] == "Bar El Cairo"


def test_solo_comercios_aprobados(cliente, entrar, bd):
    assert cliente.get("/comercios/promociones/formulario", headers=entrar("ana@voyage.test")).status_code == 403
    assert cliente.get("/comercios/promociones/formulario", headers=entrar("carla@voyage.test")).json()["detail"]["codigo"] == "comercio"
    pedir_alta(cliente, entrar, bd)
    pendiente = cliente.post("/comercios/promociones", headers=entrar("carla@voyage.test"), json=promo())
    assert pendiente.json()["detail"]["codigo"] == "aprobacion"
    assert bd("SELECT * FROM PROMOCIONES") == []


def test_1a_suscripcion_no_activa(cliente, entrar, bd):
    cabecera = comercio_aprobado(cliente, entrar, bd)
    bd("UPDATE SUSCRIPCION_COMERCIO SET estado = 'Vencida'")
    respuesta = cliente.post("/comercios/promociones", headers=cabecera, json=promo())
    assert respuesta.status_code == 403
    assert respuesta.json()["detail"]["mensaje"] == "Suscripción no activa"


def test_publicar_porcentaje_activa(cliente, entrar, bd):
    cabecera = comercio_aprobado(cliente, entrar, bd)
    respuesta = cliente.post("/comercios/promociones", headers=cabecera, json=promo())
    assert respuesta.json()["estado"] == "Activa"
    assert respuesta.json()["mensaje"] == "La promoción está publicada"
    fila = bd("SELECT * FROM PROMOCIONES")[0]
    assert fila["cuit"] == CUIT
    assert fila["id_promocion"] == 1
    assert float(fila["porcentaje_descuento"]) == 20
    assert fila["monto_descuento"] is None
    assert fila["estado"] == "Activa"
    assert fila["visible"] == 1


def test_3a_otro_porcentaje(cliente, entrar, bd):
    cabecera = comercio_aprobado(cliente, entrar, bd)
    assert cliente.post("/comercios/promociones", headers=cabecera, json=promo(porcentaje_descuento=35)).status_code == 200


def test_2a_dos_por_uno(cliente, entrar, bd):
    cabecera = comercio_aprobado(cliente, entrar, bd)
    sin_dias = cliente.post("/comercios/promociones", headers=cabecera, json=promo(tipo_beneficio="2x1", dias_validos=[]))
    assert sin_dias.json()["detail"]["opciones"] == ["Días válidos"]
    respuesta = cliente.post("/comercios/promociones", headers=cabecera,
                             json=promo(tipo_beneficio="2x1", titulo_promo="2x1 en churros", descripcion="Chocolate con 3 churros",
                                        dias_validos=["Viernes", "Lunes", "Cualquiera"], porcentaje_descuento=None))
    assert respuesta.status_code == 200
    fila = bd("SELECT * FROM PROMOCIONES")[0]
    assert fila["dias_validos"] == "Lunes,Viernes"
    assert fila["porcentaje_descuento"] is None


def test_2b_monto_fijo_y_4c(cliente, entrar, bd):
    cabecera = comercio_aprobado(cliente, entrar, bd)
    base = promo(tipo_beneficio="Monto fijo", titulo_promo="$ 5.000 off", descripcion="Menú ejecutivo", porcentaje_descuento=None)
    cero = cliente.post("/comercios/promociones", headers=cabecera, json={**base, "monto_descuento": 0, "compra_minima": 20000})
    mayor = cliente.post("/comercios/promociones", headers=cabecera, json={**base, "monto_descuento": 20000, "compra_minima": 20000})
    bien = cliente.post("/comercios/promociones", headers=cabecera, json={**base, "monto_descuento": 5000, "compra_minima": 20000})
    assert cero.json()["detail"]["mensaje"] == "Descuento inválido"
    assert mayor.json()["detail"]["codigo"] == "4.c"
    assert bien.status_code == 200
    fila = bd("SELECT * FROM PROMOCIONES")[0]
    assert float(fila["monto_descuento"]) == 5000
    assert float(fila["compra_minima"]) == 20000


def test_4a_datos_obligatorios(cliente, entrar, bd):
    cabecera = comercio_aprobado(cliente, entrar, bd)
    respuesta = cliente.post("/comercios/promociones", headers=cabecera,
                             json=promo(titulo_promo="  ", porcentaje_descuento=None, fecha_fin=None, cantidad_max_canjes=0))
    assert respuesta.json()["detail"]["opciones"] == ["Título", "Descuento", "Hasta", "Cantidad máxima de canjes"]


def test_4b_fechas_invalidas(cliente, entrar, bd):
    cabecera = comercio_aprobado(cliente, entrar, bd)
    pasada = cliente.post("/comercios/promociones", headers=cabecera, json=promo(fecha_inicio=(HOY - timedelta(days=1)).isoformat()))
    al_reves = cliente.post("/comercios/promociones", headers=cabecera, json=promo(fecha_fin=(HOY - timedelta(days=1)).isoformat()))
    assert pasada.json()["detail"]["mensaje"] == "Fechas inválidas"
    assert al_reves.json()["detail"]["codigo"] == "4.b"


def test_4c_porcentaje_fuera_de_rango(cliente, entrar, bd):
    cabecera = comercio_aprobado(cliente, entrar, bd)
    assert cliente.post("/comercios/promociones", headers=cabecera, json=promo(porcentaje_descuento=0)).json()["detail"]["codigo"] == "4.c"
    assert cliente.post("/comercios/promociones", headers=cabecera, json=promo(porcentaje_descuento=101)).json()["detail"]["codigo"] == "4.c"


def test_4d_inicio_futuro_queda_programada(cliente, entrar, bd):
    cabecera = comercio_aprobado(cliente, entrar, bd)
    inicio = HOY + timedelta(days=5)
    respuesta = cliente.post("/comercios/promociones", headers=cabecera, json=promo(fecha_inicio=inicio.isoformat()))
    assert respuesta.json()["estado"] == "Programada"
    assert respuesta.json()["mensaje"] == f"La promoción se publicará el {inicio.strftime('%d/%m/%Y')}"


def test_los_numeros_de_promocion_son_correlativos_por_comercio(cliente, entrar, bd):
    cabecera = comercio_aprobado(cliente, entrar, bd)
    for _ in range(3):
        cliente.post("/comercios/promociones", headers=cabecera, json=promo())
    assert [f["id_promocion"] for f in bd("SELECT id_promocion FROM PROMOCIONES ORDER BY id_promocion")] == [1, 2, 3]