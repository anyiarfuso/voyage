from app.controladores.controlador_mapa_admin import armar_zonas, celda
from tests.test_canjes import con_promocion


def mapa(cliente, entrar, **parametros):
    return cliente.get("/admin/mapa", headers=entrar("andres@voyage.test"), params=parametros)


def agregar_visitas(bd, lugar, cantidad):
    itinerario = bd("SELECT id_itinerario, fecha FROM DIA_ITINERARIO ORDER BY fecha DESC LIMIT 1")[0]
    for n in range(cantidad):
        bd("INSERT INTO ACTIVIDADES (descripcion, id_poi) SELECT %s, id_poi FROM PUNTO_DE_INTERES WHERE nombre = %s",
           (f"Visita extra {n}", lugar))
        actividad = bd("SELECT MAX(id_actividad) AS id FROM ACTIVIDADES")[0]["id"]
        bd("INSERT INTO DIA_ACT (id_itinerario, fecha, id_actividad, orden_secuencia, hora_inicio_prevista, hora_fin_prevista) "
           "VALUES (%s, %s, %s, %s, '09:00', '10:00')", (itinerario["id_itinerario"], itinerario["fecha"], actividad, 10 + n))


def test_solo_lo_ve_el_administrador(cliente, entrar):
    assert cliente.get("/admin/mapa").status_code == 401
    assert cliente.get("/admin/mapa", headers=entrar("ana@voyage.test")).status_code == 403
    assert cliente.get("/admin/mapa", headers=entrar("carla@voyage.test")).status_code == 403
    assert mapa(cliente, entrar, periodo="semana").status_code == 422
    assert mapa(cliente, entrar, ciudad=9999).status_code == 404
    assert mapa(cliente, entrar, ciudad="1 OR 1=1").status_code == 422


def test_visitas_planificadas_por_lugar(cliente, entrar, bd):
    datos = mapa(cliente, entrar, periodo="todo").json()
    assert datos["ciudad"]["nombre"] == "Rosario"
    assert datos["ciudades"][0]["nombre"] == "Rosario"
    nombres = {p["nombre"]: p for p in datos["puntos"]}
    assert set(nombres) == {"Museo Castagnino", "Bar El Cairo", "Café de la Bolsa", "Bodega del Puerto"}
    assert all(p["actividades"] == 1 and p["canjes"] == 0 for p in datos["puntos"])
    assert datos["indicadores"]["actividades"] == 4
    assert datos["indicadores"]["cobertura"] == 0
    assert datos["oportunidades"] == []


def test_los_viajes_cancelados_no_cuentan(cliente, entrar, bd):
    bd("UPDATE ITINERARIOS SET estado = 'Cancelado'")
    datos = mapa(cliente, entrar).json()
    assert datos["ciudades"] == [] and datos["ciudad"] is None


def test_canjes_cobertura_y_zonas_sin_comercios(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    bd("INSERT INTO CANJES (codigo_temporal, estado_canje, fecha, cuit, id_promocion, id_usuario) "
       "SELECT CONCAT('MAPA-', n.n), n.estado, NOW(), p.cuit, p.id_promocion, u.id_usuario "
       "FROM PROMOCIONES p, USUARIOS u, (SELECT 1 AS n, 'Utilizado' AS estado UNION ALL SELECT 2, 'Utilizado' "
       "UNION ALL SELECT 3, 'Expirado') n WHERE p.id_promocion = %s AND u.mail = 'ana@voyage.test'", (id_promocion,))
    agregar_visitas(bd, "Museo Castagnino", 2)
    datos = mapa(cliente, entrar, periodo="30").json()
    comercio = bd("SELECT p.nombre FROM COMERCIOS_ALIADOS ca JOIN PUNTO_DE_INTERES p ON p.id_poi = ca.id_poi")[0]["nombre"]
    assert [c["nombre"] for c in datos["comercios"]] and datos["indicadores"]["comercios"] == 1
    assert next(p for p in datos["puntos"] if p["nombre"] == comercio)["canjes"] == 2
    assert datos["indicadores"]["canjes"] == 2
    assert datos["indicadores"]["actividades"] == 6
    assert 0 < datos["indicadores"]["cobertura"] < 100
    assert [o["nombre"] for o in datos["oportunidades"]] == ["Zona Museo Castagnino"]
    assert datos["oportunidades"][0]["detalle"].startswith("3 visitas planificadas")
    assert datos["zonas"][0]["actividades"] + datos["zonas"][0]["canjes"] >= datos["zonas"][-1]["actividades"] + datos["zonas"][-1]["canjes"]


def test_los_lugares_cercanos_se_agrupan_en_la_misma_zona():
    assert celda(-32.9455, -60.6398) == celda(-32.9460, -60.6370)
    assert celda(-32.9455, -60.6398) != celda(-32.9555, -60.6560)
    puntos = [
        {"nombre": "A", "lat": -32.9455, "lng": -60.6398, "actividades": 5, "canjes": 1},
        {"nombre": "B", "lat": -32.9460, "lng": -60.6370, "actividades": 1, "canjes": 0},
        {"nombre": "C", "lat": -32.9555, "lng": -60.6560, "actividades": 4, "canjes": 0},
    ]
    zonas = armar_zonas(puntos, [{"nombre": "Comercio", "lat": -32.9457, "lng": -60.6390}])
    assert len(zonas) == 2
    centro = next(z for z in zonas if z["nombre"] == "Zona A")
    assert centro["actividades"] == 6 and centro["comercios"] == 1 and centro["lugares"] == 2
    assert next(z for z in zonas if z["nombre"] == "Zona C")["comercios"] == 0