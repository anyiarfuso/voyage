from datetime import date, timedelta

from app import churn

CONTRASENIA = "$2b$12$K7ACvmctkdfLeQwq4sExzOa837ytz.369UOO9wyjmO6QHedlns25a"


def fila(inactividad, viajes, canjes, abandono=False):
    return {"inactividad": inactividad, "sin_viaje_proximo": 0 if viajes else 1, "viajes": viajes, "canjes": canjes,
            "antiguedad": 3, "renovaciones": 1, "consultas": 0, "abandono": abandono}


def ver(cliente, entrar):
    return cliente.get("/admin/riesgo", headers=entrar("andres@voyage.test"))


def crear_viajero(bd, n):
    bd("INSERT INTO USUARIOS (nombre_completo, contrasenia, mail, estado_usuario, rol) VALUES (%s, %s, %s, 'Activo', 'Viajero')",
       (f"Riesgo {n:02d}", CONTRASENIA, f"riesgo{n}@voyage.test"))
    return bd("SELECT id_usuario FROM USUARIOS WHERE mail = %s", (f"riesgo{n}@voyage.test",))[0]["id_usuario"]


def suscribir(bd, id_usuario, inicio, fin, estado="Activa"):
    bd("INSERT INTO SUSCRIPCIONES (fecha_inicio, fecha_vencimiento, estado_suscripcion, id_usuario, id_plan) "
       "SELECT %s, %s, %s, %s, id_plan FROM PLANES WHERE nombre = 'Suscripción mensual'", (inicio, fin, estado, id_usuario))


def consultas(bd, id_usuario, fecha, cantidad):
    for _ in range(cantidad):
        bd("INSERT INTO CONSULTAS_SOPORTE (motivo, mensaje, fecha, id_usuario) VALUES ('Otro', 'Prueba', %s, %s)",
           (fecha, id_usuario))


def test_el_modelo_aprende_quien_no_renueva():
    filas = [fila(5 + i % 7, 2, 3) for i in range(15)] + [fila(70 + i % 20, 0, 0, True) for i in range(15)]
    assert churn.puede_entrenar(filas)
    modelo = churn.entrenar(filas)
    activo, inactivo = fila(3, 2, 4), fila(90, 0, 0)
    assert churn.probabilidad(modelo, inactivo) > 0.8 > 0.2 > churn.probabilidad(modelo, activo)
    assert churn.nivel(churn.probabilidad(modelo, inactivo)) == "Alto"
    assert churn.validar(filas) >= 90
    motivos = churn.explicar(modelo, inactivo)
    assert len(motivos) == 2 and any("90 días que no usa Voyage" in m or "cupones" in m or "viajes" in m for m in motivos)
    assert churn.explicar(modelo, activo) == []
    assert {f["factor"] for f in churn.importancia(modelo)} <= set(churn.NOMBRES_FACTORES.values())


def test_hacen_falta_suficientes_datos():
    assert not churn.puede_entrenar([fila(5, 1, 1)] * 30)
    assert not churn.puede_entrenar([fila(5, 1, 1), fila(80, 0, 0, True)] * 5)


def test_solo_lo_ve_el_administrador(cliente, entrar):
    assert cliente.get("/admin/riesgo").status_code == 401
    assert cliente.get("/admin/riesgo", headers=entrar("ana@voyage.test")).status_code == 403
    assert cliente.get("/admin/riesgo", headers=entrar("carla@voyage.test")).status_code == 403


def test_sin_historial_no_entrena(cliente, entrar):
    datos = ver(cliente, entrar).json()
    assert datos["listo"] is False and datos["entrenadas"] == 0
    assert datos["suscriptores"] == [] and datos["activas"] == 1


def test_detecta_suscriptores_en_riesgo_y_cancelados(cliente, entrar, bd):
    hoy = date.today()
    inicio, fin = hoy - timedelta(days=70), hoy - timedelta(days=40)
    for n in range(24):
        id_usuario = crear_viajero(bd, n)
        suscribir(bd, id_usuario, inicio, fin)
        if n % 2 == 0:
            suscribir(bd, id_usuario, fin + timedelta(days=1), hoy + timedelta(days=20 + n))
            bd("INSERT INTO VOTO_ACTIVIDAD (id_actividad, id_voto, valor_voto, fecha_voto, id_usuario) "
               "SELECT MIN(id_actividad), %s, 'A favor', %s, %s FROM ACTIVIDADES", (100 + n, fin - timedelta(days=8), id_usuario))
            bd("INSERT INTO VOTO_ACTIVIDAD (id_actividad, id_voto, valor_voto, fecha_voto, id_usuario) "
               "SELECT MIN(id_actividad), %s, 'A favor', %s, %s FROM ACTIVIDADES", (200 + n, hoy - timedelta(days=1), id_usuario))
        else:
            consultas(bd, id_usuario, fin - timedelta(days=30), 2)
    dormido = crear_viajero(bd, 90)
    suscribir(bd, dormido, inicio, fin)
    suscribir(bd, dormido, fin + timedelta(days=1), hoy + timedelta(days=5))
    consultas(bd, dormido, hoy - timedelta(days=60), 2)
    cancelo = crear_viajero(bd, 91)
    suscribir(bd, cancelo, hoy - timedelta(days=10), hoy + timedelta(days=20), "Cancelada")

    datos = ver(cliente, entrar).json()
    assert datos["listo"] is True
    assert datos["entrenadas"] == 25 and datos["tasa_abandono"] == 48
    assert datos["precision"] >= 80
    assert datos["canceladas"] == [{"nombre": "Riesgo 91", "plan": "Suscripción mensual", "vence_en": 20}]
    assert datos["resumen"]["cancelaron"] == 1
    primero = datos["suscriptores"][0]
    assert primero["nombre"] == "Riesgo 90" and primero["nivel"] == "Alto" and primero["vence_en"] == 5
    assert primero["motivos"] and all(isinstance(m, str) for m in primero["motivos"])
    assert all(s["nombre"] != "Riesgo 00" for s in datos["suscriptores"])
    assert datos["resumen"]["alto"] + datos["resumen"]["medio"] + datos["resumen"]["bajo"] == datos["activas"]
    assert len(datos["factores"]) == 3