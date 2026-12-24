from datetime import date, datetime, timedelta

from tests.test_canjes import con_promocion

PERFILES = ["Cultura", "Naturaleza", "Vida nocturna"]


def crear_viajeros(bd, cantidad):
    clave = bd("SELECT contrasenia FROM USUARIOS WHERE mail = 'ana@voyage.test'")[0]["contrasenia"]
    for i in range(cantidad):
        bd("INSERT INTO USUARIOS (nombre_completo, contrasenia, mail, estado_usuario, rol) VALUES (%s, %s, %s, 'Activo', 'Viajero')",
           (f"Cliente {i}", clave, f"cliente{i}@voyage.test"))
        bd("INSERT INTO PREFERENCIAS_USUARIO (id_usuario, id_preferencia, preferencia, tipo_preferencia, valor, id_categoria) "
           "SELECT u.id_usuario, 1, c.nombre_categoria, 'Categoría de interés', 'Muy alto', c.id_categoria "
           "FROM USUARIOS u, CATEGORIAS c WHERE u.mail = %s AND c.nombre_categoria = %s",
           (f"cliente{i}@voyage.test", PERFILES[i % 3]))


def canjear(bd, id_promocion, fecha, codigo, mail="ana@voyage.test"):
    bd("INSERT INTO CANJES (codigo_temporal, estado_canje, fecha, cuit, id_promocion, id_usuario) "
       "SELECT %s, 'Utilizado', %s, p.cuit, p.id_promocion, u.id_usuario "
       "FROM PROMOCIONES p, USUARIOS u WHERE p.id_promocion = %s AND u.mail = %s",
       (codigo, fecha, id_promocion, mail))


def hace(dias, hora=12):
    return (datetime.now() - timedelta(days=dias)).replace(hour=hora, minute=0, second=0, microsecond=0)


def ultimo(dia_semana, hora):
    hoy = datetime.now().replace(minute=0, second=0, microsecond=0)
    atras = (hoy.weekday() - dia_semana) % 7 or 7
    return (hoy - timedelta(days=atras)).replace(hour=hora)


def metricas(cliente, cabecera, **params):
    return cliente.get("/comercios/metricas", headers=cabecera, params=params)


def test_por_defecto_muestra_los_ultimos_90_dias(cliente, entrar, bd):
    cabecera, _ = con_promocion(cliente, entrar, bd)
    datos = metricas(cliente, cabecera).json()
    assert datos["periodo"] == "90" and datos["dias"] == 90
    assert datos["hasta"] == date.today().isoformat()
    assert datos["resumen"]["canjes"] == 0 and datos["resumen"]["estrella"] is None
    assert len(datos["tendencia"]["meses"]) == 6 and datos["tendencia"]["proyeccion"] is None
    assert datos["perfiles"]["segmentos"] == [] and datos["horas_pico"]["pico"] is None


def test_resumen_compara_con_el_periodo_anterior(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    for i in range(6):
        canjear(bd, id_promocion, hace(2), f"R-{i}")
    for i in range(4):
        canjear(bd, id_promocion, hace(40), f"A-{i}")
    resumen = metricas(cliente, cabecera, periodo="30").json()["resumen"]
    assert resumen["canjes"] == 6 and resumen["variacion"] == 50 and resumen["clientes"] == 1
    assert resumen["promos_activas"] >= 1
    assert resumen["estrella"]["canjes"] == 6 and resumen["estrella"]["porcentaje"] == 100


def test_proyeccion_de_canjes(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    primero = date.today().replace(day=1)
    for atras, cantidad in ((5, 2), (4, 4), (3, 6), (2, 8), (1, 10)):
        mes = primero
        for _ in range(atras):
            mes = (mes - timedelta(days=1)).replace(day=1)
        for i in range(cantidad):
            canjear(bd, id_promocion, datetime.combine(mes + timedelta(days=3), datetime.min.time()), f"M-{atras}-{i}")
    tendencia = metricas(cliente, cabecera).json()["tendencia"]
    assert [m["canjes"] for m in tendencia["meses"]][:5] == [2, 4, 6, 8, 10]
    assert tendencia["proyeccion"]["valor"] == 12 and tendencia["proyeccion"]["tendencia"] > 0


def test_perfiles_de_los_clientes_del_periodo(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    crear_viajeros(bd, 9)
    for i in (0, 3, 6, 1, 4, 2):
        canjear(bd, id_promocion, hace(1), f"P-{i}", f"cliente{i}@voyage.test")
    canjear(bd, id_promocion, hace(1), "P-otra", "cliente0@voyage.test")
    canjear(bd, id_promocion, hace(120), "P-vieja", "cliente7@voyage.test")
    perfiles = metricas(cliente, cabecera).json()["perfiles"]
    assert perfiles["clientes"] == 6 and perfiles["canjes"] == 7
    primero = perfiles["segmentos"][0]
    assert primero["nombre"].startswith("Culturales") and primero["clientes"] == 3 and primero["porcentaje"] == 50
    assert sum(s["clientes"] for s in perfiles["segmentos"]) + perfiles["sin_perfil"] == 6
    assert "culturales" in perfiles["sugerencia"]
    assert all("ids" not in s for s in perfiles["segmentos"])
    corto = metricas(cliente, cabecera, periodo="rango", desde=hace(1).date().isoformat(), hasta=hace(1).date().isoformat()).json()
    assert corto["perfiles"]["clientes"] == 6
    sin_nadie = metricas(cliente, cabecera, periodo="rango", desde=hace(10).date().isoformat(), hasta=hace(5).date().isoformat()).json()
    assert sin_nadie["perfiles"]["segmentos"] == []


def test_horas_pico_y_dia_flojo(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    for i in range(8):
        canjear(bd, id_promocion, ultimo(4, 21), f"V-{i}")
    for i in range(4):
        canjear(bd, id_promocion, ultimo(5, 13), f"S-{i}")
    for i in range(2):
        canjear(bd, id_promocion, ultimo(0, 2), f"L-{i}")
    for i in range(30):
        canjear(bd, id_promocion, hace(200), f"VIEJO-{i}")
    horas = metricas(cliente, cabecera).json()["horas_pico"]
    assert horas["total"] == 14
    assert horas["matriz"][4][3] == 8 and horas["matriz"][5][1] == 4 and horas["matriz"][0][4] == 2
    assert horas["pico"] == {"dia": "Viernes", "franja": "Noche 20–24 h", "cantidad": 8}
    assert horas["flojo"]["dia"] == "Martes"


def test_rango_de_fechas(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    canjear(bd, id_promocion, hace(45), "D-1")
    canjear(bd, id_promocion, hace(5), "D-2")
    desde, hasta = hace(60).date().isoformat(), hace(30).date().isoformat()
    datos = metricas(cliente, cabecera, periodo="rango", desde=desde, hasta=hasta).json()
    assert datos["resumen"]["canjes"] == 1 and datos["dias"] == 31 and datos["desde"] == desde
    assert sum(m["canjes"] for m in datos["tendencia"]["meses"]) == 1
    hoy = date.today()
    for d, h in [("2026-13-01", "2026-12-01"), (hoy.isoformat(), "2020-01-01"),
                 ("2020-01-01", hoy.isoformat()), (hoy.isoformat(), "2999-01-01")]:
        respuesta = metricas(cliente, cabecera, periodo="rango", desde=d, hasta=h)
        assert respuesta.status_code == 422 and respuesta.json()["detail"]["codigo"] == "fechas"
    assert metricas(cliente, cabecera, periodo="7").status_code == 400
    assert metricas(cliente, cabecera, periodo="anio").json()["desde"] == hoy.replace(month=1, day=1).isoformat()


def test_descargar_informe(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    canjear(bd, id_promocion, hace(3), "I-1")
    respuesta = cliente.get("/comercios/metricas/informe", headers=cabecera, params={"periodo": "30"})
    assert respuesta.status_code == 200
    assert respuesta.headers["content-type"] == "application/pdf"
    assert respuesta.content.startswith(b"%PDF") and b"Resumen del per" in respuesta.content
    assert "metricas-voyage-" in respuesta.headers["content-disposition"]
    error = cliente.get("/comercios/metricas/informe", headers=cabecera,
                        params={"periodo": "rango", "desde": "2026-12-10", "hasta": "2026-12-01"})
    assert error.status_code == 422


def test_solo_lo_ve_el_comercio(cliente, entrar):
    for ruta in ("/comercios/metricas", "/comercios/metricas/informe"):
        assert cliente.get(ruta, headers=entrar("ana@voyage.test")).status_code == 403
        assert cliente.get(ruta).status_code == 401