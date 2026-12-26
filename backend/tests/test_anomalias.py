from datetime import date, timedelta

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



def test_detalle_de_un_pico_de_canjes(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    for i in range(12):
        bd("INSERT INTO CANJES (codigo_temporal, estado_canje, fecha, cuit, id_promocion, id_usuario) "
           "SELECT %s, 'Utilizado', NOW(), cuit, id_promocion, (SELECT id_usuario FROM USUARIOS WHERE mail = 'ana@voyage.test') "
           "FROM PROMOCIONES WHERE id_promocion = %s", (f"PICO-{i}", id_promocion))
    admin = entrar("andres@voyage.test")
    alerta = next(f for f in cliente.get("/admin/panel", headers=admin).json()["para_revisar"] if f["tipo"] == "anomalia")
    assert alerta["anomalia"] == "canjes"
    _, cuit, promo = alerta["destino"].split(":")
    parametros = {"tipo": "canjes", "cuit": cuit, "promocion": promo}
    assert cliente.get("/admin/panel/anomalia", params=parametros, headers=entrar("ana@voyage.test")).status_code == 403
    detalle = cliente.get("/admin/panel/anomalia", params=parametros, headers=admin).json()
    assert len(detalle["serie"]) == 30 and detalle["serie"][-1]["pico"] and detalle["serie"][-1]["valor"] == 12
    assert detalle["pico"]["valor"] == 12 and detalle["pico"]["z"] >= 3 and detalle["umbral"] == 3
    assert sum(detalle["por_hora"]) == 12 and detalle["clientes"] == 1 and detalle["max_por_cliente"] == 12
    assert any("mismo viajero" in l for l in detalle["lecturas"])
    assert cliente.get("/admin/panel/anomalia", params={**parametros, "promocion": 9999}, headers=admin).status_code == 404
    assert cliente.get("/admin/panel/anomalia", params={**parametros, "tipo": "otra"}, headers=admin).status_code == 422


def test_detalle_de_un_aumento_de_reportes(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    for motivo in ("Información falsa", "Información falsa", "El comercio no la respeta"):
        bd("INSERT INTO REPORTES_PROMOCION (fecha, estado, motivo, cuit, id_promocion, id_usuario) "
           "SELECT NOW(), 'Pendiente', %s, cuit, id_promocion, (SELECT id_usuario FROM USUARIOS WHERE mail = 'ana@voyage.test') "
           "FROM PROMOCIONES WHERE id_promocion = %s", (motivo, id_promocion))
    admin = entrar("andres@voyage.test")
    alerta = next(f for f in cliente.get("/admin/panel", headers=admin).json()["para_revisar"] if f.get("anomalia") == "reportes")
    _, cuit, promo = alerta["destino"].split(":")
    detalle = cliente.get("/admin/panel/anomalia", params={"tipo": "reportes", "cuit": cuit, "promocion": promo}, headers=admin).json()
    assert detalle["semana"] == 3 and detalle["habitual_semanal"] == 0
    assert detalle["motivos"][0] == {"motivo": "Información falsa", "cantidad": 2}
    assert "Información falsa" in detalle["lecturas"][1]