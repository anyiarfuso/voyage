from datetime import date, datetime, timedelta

from app.controladores.controlador_panel_admin import proyectar
from app.tareas_diarias import ejecutar_tareas
from tests.test_canjes import con_promocion


def panel(cliente, entrar, periodo="mes"):
    return cliente.get("/admin/panel", headers=entrar("andres@voyage.test"), params={"periodo": periodo})


def indicador(datos, titulo):
    return next(i for i in datos["indicadores"] if i["titulo"] == titulo)


def test_solo_lo_ve_el_administrador(cliente, entrar):
    assert cliente.get("/admin/panel", headers=entrar("ana@voyage.test")).status_code == 403
    assert cliente.get("/admin/panel").status_code == 401
    assert panel(cliente, entrar, "anio").status_code == 422


def test_indicadores_con_los_datos_de_la_base(cliente, entrar, bd):
    datos = panel(cliente, entrar).json()
    viajeros = bd("SELECT COUNT(*) AS n FROM USUARIOS WHERE rol = 'Viajero' AND estado_usuario = 'Activo'")[0]["n"]
    assert indicador(datos, "Usuarios activos")["valor"] == viajeros
    assert indicador(datos, "Suscriptores Premium")["valor"] == 1
    assert indicador(datos, "Suscriptores Premium")["detalle"] == f"{round(100 / viajeros)}% de los usuarios"
    assert [i["titulo"] for i in datos["indicadores"]] == ["Usuarios activos", "Suscriptores Premium", "Comercios activos", "Canjes"]


def test_canjes_del_periodo(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    bd("INSERT INTO CANJES (codigo_temporal, estado_canje, fecha, cuit, id_promocion, id_usuario) "
       "SELECT 'PANEL-1', 'Utilizado', NOW(), cuit, id_promocion, (SELECT id_usuario FROM USUARIOS WHERE mail = 'ana@voyage.test') "
       "FROM PROMOCIONES WHERE id_promocion = %s", (id_promocion,))
    for periodo in ("hoy", "semana", "mes"):
        assert indicador(panel(cliente, entrar, periodo).json(), "Canjes")["valor"] == 1


def test_ingresos_de_los_ultimos_6_meses(cliente, entrar, bd):
    suscripcion = bd("SELECT s.id_suscripcion FROM SUSCRIPCIONES s JOIN USUARIOS u ON u.id_usuario = s.id_usuario "
                     "WHERE u.mail = 'pedro@voyage.test' LIMIT 1")[0]["id_suscripcion"]
    bd("INSERT INTO PAGO_SUSCRIPCION (id_suscripcion, nro_pago, fecha_pago, precio, estado_pago) VALUES "
       "(%s, 91, NOW(), 6.99, 'Aprobado'), (%s, 92, NOW(), 6.99, 'Rechazado')", (suscripcion, suscripcion))
    datos = panel(cliente, entrar).json()
    assert len(datos["ingresos"]) == 6
    assert datos["ingresos"][-1]["suscripciones"] >= 6.99
    ultimo = datos["ingresos"][-1]
    assert datos["total_mes"] == round(ultimo["suscripciones"] + ultimo["comercios"] + ultimo["publicidad"], 2)
    assert datos["ingresos_periodo"]["suscripciones"] >= 6.99
    assert datos["mes_actual"].endswith(str(datetime.now().year))


def test_para_revisar_con_promociones_reportadas(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    bd("INSERT INTO REPORTES_PROMOCION (fecha, estado, motivo, cuit, id_promocion, id_usuario) "
       "SELECT NOW(), 'Pendiente', 'El comercio no aceptó el código', p.cuit, p.id_promocion, u.id_usuario "
       "FROM PROMOCIONES p, USUARIOS u WHERE p.id_promocion = %s "
       "AND u.mail IN ('ana@voyage.test', 'pedro@voyage.test', 'sofia@voyage.test')", (id_promocion,))
    revisar = panel(cliente, entrar).json()["para_revisar"]
    altas = bd("SELECT COUNT(*) AS n FROM COMERCIOS_ALIADOS WHERE estado_solicitud = 'Pendiente de revisión'")[0]["n"]
    assert revisar[0] == {"tipo": "altas", "titulo": "Altas comerciales", "detalle": "Pagadas, esperan aprobación", "cantidad": altas}
    assert revisar[1]["tipo"] == "locales"
    promocion = revisar[2]
    assert promocion["titulo"] == "Promoción con 3 reportes"
    assert promocion["destino"].endswith(f":{id_promocion}")


def test_el_resumen_diario_lleva_al_panel(bd):
    ejecutar_tareas()
    aviso = bd("SELECT n.destino FROM NOTIFICACIONES n JOIN USUARIOS u ON u.id_usuario = n.id_usuario "
               "WHERE u.mail = 'andres@voyage.test' AND n.titulo = 'Resumen del día'")
    assert aviso == [{"destino": "admin:panel"}]


def test_rango_de_fechas_valida_los_datos(cliente, entrar):
    hoy = datetime.now().date()
    for desde, hasta in [("2026-13-01", "2026-12-01"), (hoy.isoformat(), "2020-01-01"),
                         ("2020-01-01", hoy.isoformat()), (hoy.isoformat(), "2999-01-01")]:
        respuesta = cliente.get("/admin/panel", headers=entrar("andres@voyage.test"),
                                params={"periodo": "rango", "desde": desde, "hasta": hasta})
        assert respuesta.status_code == 422
        assert respuesta.json()["detail"]["codigo"] == "fechas"


def test_rango_de_fechas_cuenta_solo_lo_del_periodo(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    bd("INSERT INTO CANJES (codigo_temporal, estado_canje, fecha, cuit, id_promocion, id_usuario) "
       "SELECT 'RANGO-1', 'Utilizado', DATE_SUB(NOW(), INTERVAL 40 DAY), cuit, id_promocion, "
       "(SELECT id_usuario FROM USUARIOS WHERE mail = 'ana@voyage.test') FROM PROMOCIONES WHERE id_promocion = %s", (id_promocion,))
    hoy = datetime.now().date()
    desde = (hoy - timedelta(days=60)).isoformat()
    datos = cliente.get("/admin/panel", headers=entrar("andres@voyage.test"),
                        params={"periodo": "rango", "desde": desde, "hasta": (hoy - timedelta(days=30)).isoformat()}).json()
    assert indicador(datos, "Canjes")["valor"] == 1
    assert datos["desde"] == desde
    assert datos["dias"] == 31
    assert datos["comercios_top"][0]["cantidad"] == 1
    assert indicador(panel(cliente, entrar, "semana").json(), "Canjes")["valor"] == 0


def test_proyeccion_con_regresion_lineal():
    meses = [date(2026, m, 1) for m in range(7, 13)]
    proyeccion = proyectar(meses, [100, 200, 300, 400, 500, 120], date(2026, 12, 22))
    assert proyeccion["mes"] == "Dic"
    assert proyeccion["valor"] == 600
    assert proyeccion["minimo"] == proyeccion["maximo"] == 600
    assert proyeccion["r2"] == 1.0
    assert proyeccion["meses_usados"] == 5
    assert proyeccion["acumulado"] == 120
    assert proyeccion["avance"] == 20
    assert proyectar(meses, [0, 0, 0, 0, 30, 10], date(2026, 12, 22)) is None
    assert proyectar(meses[:3], [10, 20, 30], date(2026, 9, 5)) is None


def test_descargar_informe_en_pdf(cliente, entrar):
    assert cliente.get("/admin/panel/informe", headers=entrar("ana@voyage.test")).status_code == 403
    respuesta = cliente.get("/admin/panel/informe", headers=entrar("andres@voyage.test"), params={"periodo": "semana"})
    assert respuesta.status_code == 200
    assert respuesta.headers["content-type"] == "application/pdf"
    assert respuesta.content.startswith(b"%PDF")
    assert "informe-voyage-" in respuesta.headers["content-disposition"]
    assert b"Informe de m" in respuesta.content
    error = cliente.get("/admin/panel/informe", headers=entrar("andres@voyage.test"),
                        params={"periodo": "rango", "desde": "2026-12-10", "hasta": "2026-12-01"})
    assert error.status_code == 422


def test_el_informe_incluye_la_salud_de_la_plataforma(cliente, entrar):
    contenido = cliente.get("/admin/panel/informe", headers=entrar("andres@voyage.test"), params={"periodo": "mes"}).content
    for texto in (b"Suscriptores en riesgo", b"Calidad de datos", b"Servicios externos", b"respaldo"):
        assert texto in contenido