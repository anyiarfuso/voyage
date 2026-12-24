from datetime import datetime, timedelta

from tests.test_canjes import con_promocion


def canjes_en(bd, id_promocion, fecha, cantidad, prefijo):
    for i in range(cantidad):
        bd("INSERT INTO CANJES (codigo_temporal, estado_canje, fecha, cuit, id_promocion, id_usuario) "
           "SELECT %s, 'Utilizado', %s, cuit, id_promocion, (SELECT id_usuario FROM USUARIOS WHERE mail = 'ana@voyage.test') "
           "FROM PROMOCIONES WHERE id_promocion = %s", (f"{prefijo}-{i}", fecha, id_promocion))


def ultimo(dia_semana, hora):
    hoy = datetime.now().replace(minute=0, second=0, microsecond=0)
    atras = (hoy.weekday() - dia_semana) % 7 or 7
    return (hoy - timedelta(days=atras)).replace(hour=hora)


def test_pocos_canjes_no_calcula_pico(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    canjes_en(bd, id_promocion, ultimo(4, 21), 3, "A")
    datos = cliente.get("/comercios/canjes/horas-pico", headers=cabecera).json()
    assert datos["total"] == 3 and datos["pico"] is None
    assert len(datos["matriz"]) == 7 and len(datos["matriz"][0]) == 5


def test_encuentra_el_pico_y_el_dia_flojo(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    canjes_en(bd, id_promocion, ultimo(4, 21), 8, "V")
    canjes_en(bd, id_promocion, ultimo(5, 13), 4, "S")
    canjes_en(bd, id_promocion, ultimo(0, 2), 2, "L")
    canjes_en(bd, id_promocion, datetime.now() - timedelta(days=200), 30, "VIEJO")
    datos = cliente.get("/comercios/canjes/horas-pico", headers=cabecera).json()
    assert datos["total"] == 14
    assert datos["matriz"][4][3] == 8 and datos["matriz"][5][1] == 4 and datos["matriz"][0][4] == 2
    assert datos["pico"] == {"dia": "Viernes", "franja": "Noche 20–24 h", "cantidad": 8}
    assert datos["flojo"]["dia"] == "Martes" and datos["flojo"]["cantidad"] == 0


def test_solo_lo_ve_el_comercio(cliente, entrar):
    assert cliente.get("/comercios/canjes/horas-pico", headers=entrar("ana@voyage.test")).status_code == 403
    assert cliente.get("/comercios/canjes/horas-pico").status_code == 401



def test_resumen_de_los_ultimos_30_dias(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    vacio = cliente.get("/comercios/canjes/ultimos-30-dias", headers=cabecera).json()
    assert vacio["canjes"] == 0 and vacio["variacion"] is None and vacio["estrella"] is None
    canjes_en(bd, id_promocion, datetime.now() - timedelta(days=2), 6, "R")
    canjes_en(bd, id_promocion, datetime.now() - timedelta(days=40), 4, "ANT")
    datos = cliente.get("/comercios/canjes/ultimos-30-dias", headers=cabecera).json()
    assert datos["canjes"] == 6 and datos["variacion"] == 50 and datos["clientes"] == 1
    assert datos["promos_activas"] >= 1
    assert datos["estrella"]["canjes"] == 6 and datos["estrella"]["porcentaje"] == 100
    assert cliente.get("/comercios/canjes/ultimos-30-dias", headers=entrar("ana@voyage.test")).status_code == 403