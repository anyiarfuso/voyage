from datetime import date, datetime, timedelta

from app.anomalias import aumento_de_reportes, detectar, picos_de_canjes
from tests.test_canjes import con_promocion

HOY = date(2026, 12, 23)


def fila(dia, cantidad, id_promocion=1):
    return {"cuit": "30-1", "id_promocion": id_promocion, "dia": dia, "cantidad": cantidad,
            "titulo_promo": "2x1", "razon_social": "Bar"}


def historial(por_dia, id_promocion=1):
    return [fila(HOY - timedelta(days=d), por_dia, id_promocion) for d in range(1, 29)]


def test_detecta_un_pico_de_canjes():
    alertas = picos_de_canjes(historial(2) + [fila(HOY, 20)], HOY)
    assert len(alertas) == 1
    assert alertas[0]["titulo"] == "Pico de canjes inusual"
    assert alertas[0]["cantidad"] == 20
    assert "20 canjes hoy, lo habitual es 2 por día" in alertas[0]["detalle"]
    assert alertas[0]["destino"] == "promocion:30-1:1"


def test_no_alerta_si_es_lo_habitual_o_son_pocos():
    assert picos_de_canjes(historial(10) + [fila(HOY, 12)], HOY) == []
    assert picos_de_canjes([fila(HOY, 4)], HOY) == []


def test_el_pico_de_ayer_sigue_apareciendo_hoy():
    alertas = picos_de_canjes(historial(1)[1:] + [fila(HOY - timedelta(days=1), 15)], HOY)
    assert len(alertas) == 1 and "15 canjes ayer" in alertas[0]["detalle"]


def test_detecta_aumento_de_reportes():
    base = {"cuit": "30-1", "id_promocion": 1, "titulo_promo": "2x1", "razon_social": "Bar"}
    assert len(aumento_de_reportes([{**base, "semana": 3, "anteriores": 0}])) == 1
    assert aumento_de_reportes([{**base, "semana": 1, "anteriores": 0}]) == []
    assert aumento_de_reportes([{**base, "semana": 3, "anteriores": 8}]) == []


def test_ordena_por_cantidad():
    datos = historial(1, 1) + [fila(HOY, 9, 1)] + historial(1, 2) + [fila(HOY, 30, 2)]
    assert [a["cantidad"] for a in detectar(datos, [], HOY)] == [30, 9]


def test_el_panel_del_admin_muestra_la_anomalia(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    for i in range(12):
        bd("INSERT INTO CANJES (codigo_temporal, estado_canje, fecha, cuit, id_promocion, id_usuario) "
           "SELECT %s, 'Utilizado', NOW(), cuit, id_promocion, (SELECT id_usuario FROM USUARIOS WHERE mail = 'ana@voyage.test') "
           "FROM PROMOCIONES WHERE id_promocion = %s", (f"PICO-{i}", id_promocion))
    revisar = cliente.get("/admin/panel", headers=entrar("andres@voyage.test")).json()["para_revisar"]
    alerta = next(f for f in revisar if f["tipo"] == "anomalia")
    assert alerta["cantidad"] == 12
    assert alerta["destino"].endswith(f":{id_promocion}")
    assert "12 canjes hoy, lo habitual es 0 por día" in alerta["detalle"]


def test_proyeccion_de_canjes_del_comercio(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    vacia = cliente.get("/comercios/canjes/proyeccion", headers=cabecera).json()
    assert len(vacia["meses"]) == 6 and vacia["proyeccion"] is None
    primero = date.today().replace(day=1)
    for atras, cantidad in ((5, 2), (4, 4), (3, 6), (2, 8), (1, 10)):
        mes = primero
        for _ in range(atras):
            mes = (mes - timedelta(days=1)).replace(day=1)
        for i in range(cantidad):
            bd("INSERT INTO CANJES (codigo_temporal, estado_canje, fecha, cuit, id_promocion, id_usuario) "
               "SELECT %s, 'Utilizado', %s, cuit, id_promocion, (SELECT id_usuario FROM USUARIOS WHERE mail = 'ana@voyage.test') "
               "FROM PROMOCIONES WHERE id_promocion = %s",
               (f"MES-{atras}-{i}", datetime.combine(mes + timedelta(days=3), datetime.min.time()), id_promocion))
    datos = cliente.get("/comercios/canjes/proyeccion", headers=cabecera).json()
    assert [m["canjes"] for m in datos["meses"]][:5] == [2, 4, 6, 8, 10]
    assert datos["proyeccion"]["valor"] == 12
    assert datos["proyeccion"]["tendencia"] > 0
    assert cliente.get("/comercios/canjes/proyeccion", headers=entrar("ana@voyage.test")).status_code == 403
    assert cliente.get("/comercios/canjes/proyeccion").status_code == 401