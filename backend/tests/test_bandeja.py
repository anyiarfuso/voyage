from datetime import datetime, timedelta


def notificar(bd, mail, titulo, minutos=0, leida=False):
    bd("INSERT INTO NOTIFICACIONES (titulo, mensaje, fecha_hora, leida, id_usuario, id_tipo) "
       "SELECT %s, 'Mensaje de prueba', %s, %s, u.id_usuario, (SELECT MIN(id_tipo) FROM TIPOS_NOTIFICACION) "
       "FROM USUARIOS u WHERE u.mail = %s",
       (titulo, datetime.now() - timedelta(minutes=minutos), leida, mail))


def test_lista_las_propias_de_la_mas_nueva_a_la_mas_vieja(cliente, entrar, bd):
    notificar(bd, "ana@voyage.test", "Vieja", minutos=60, leida=True)
    notificar(bd, "ana@voyage.test", "Nueva", minutos=1)
    notificar(bd, "pedro@voyage.test", "De Pedro")
    datos = cliente.get("/notificaciones", headers=entrar("ana@voyage.test")).json()
    assert [n["titulo"] for n in datos["notificaciones"]] == ["Nueva", "Vieja"]
    assert all("destino" in n for n in datos["notificaciones"])
    assert (datos["total"], datos["no_leidas"]) == (2, 1)
    assert cliente.get("/notificaciones/no-leidas", headers=entrar("ana@voyage.test")).json() == {"no_leidas": 1}


def test_marcar_una_y_todas_como_leidas(cliente, entrar, bd):
    for i in range(3):
        notificar(bd, "ana@voyage.test", f"Aviso {i}", minutos=i)
    cabecera = entrar("ana@voyage.test")
    primera = cliente.get("/notificaciones", headers=cabecera).json()["notificaciones"][0]
    assert cliente.post(f"/notificaciones/{primera['id_notificacion']}/leida", headers=cabecera).json() == {"no_leidas": 2}
    assert cliente.post("/notificaciones/leidas", headers=cabecera).json() == {"no_leidas": 0}
    assert len(bd("SELECT * FROM NOTIFICACIONES")) == 3


def test_no_se_puede_marcar_la_de_otro(cliente, entrar, bd):
    notificar(bd, "pedro@voyage.test", "De Pedro")
    id_ajena = bd("SELECT id_notificacion FROM NOTIFICACIONES")[0]["id_notificacion"]
    assert cliente.post(f"/notificaciones/{id_ajena}/leida", headers=entrar("ana@voyage.test")).status_code == 404
    assert bd("SELECT leida FROM NOTIFICACIONES")[0]["leida"] == 0


def test_paginado_y_todos_los_roles(cliente, entrar, bd):
    for i in range(17):
        notificar(bd, "andres@voyage.test", f"Admin {i}", minutos=i)
    cabecera = entrar("andres@voyage.test")
    primera = cliente.get("/notificaciones", headers=cabecera).json()
    assert (len(primera["notificaciones"]), primera["paginas"]) == (15, 2)
    assert len(cliente.get("/notificaciones", headers=cabecera, params={"pagina": 2}).json()["notificaciones"]) == 2
    assert cliente.get("/notificaciones", headers=entrar("carla@voyage.test")).status_code == 200
    assert cliente.get("/notificaciones").status_code == 401