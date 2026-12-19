def id_tipo(bd, nombre):
    return bd("SELECT id_tipo FROM TIPOS_NOTIFICACION WHERE nombre = %s", (nombre,))[0]["id_tipo"]


def test_configuracion_solo_muestra_las_del_rol_y_configurables(cliente, entrar):
    configuracion = cliente.get("/notificaciones/configuracion", headers=entrar("ana@voyage.test")).json()
    nombres = [t["nombre"] for t in configuracion]
    assert len(configuracion) == 7
    assert "Cobros de la suscripción" not in nombres
    assert all(t["activa"] for t in configuracion)


def test_desactivar_y_volver_a_activar(cliente, entrar, bd):
    cabecera = entrar("ana@voyage.test")
    tipo = id_tipo(bd, "Clima en el destino")
    assert cliente.put(f"/notificaciones/configuracion/{tipo}", headers=cabecera, json={"activa": False}).status_code == 200
    configuracion = {t["id_tipo"]: t["activa"] for t in cliente.get("/notificaciones/configuracion", headers=cabecera).json()}
    assert configuracion[tipo] is False
    cliente.put(f"/notificaciones/configuracion/{tipo}", headers=cabecera, json={"activa": True})
    assert bd("SELECT activa FROM CONFIG_NOTIF WHERE id_tipo = %s", (tipo,))[0]["activa"] == 1


def test_rn28_cobros_no_se_pueden_desactivar(cliente, entrar, bd):
    respuesta = cliente.put(f"/notificaciones/configuracion/{id_tipo(bd, 'Cobros de la suscripción')}",
                            headers=entrar("ana@voyage.test"), json={"activa": False})
    assert respuesta.status_code == 400
    assert respuesta.json()["detail"]["codigo"] == "RN28"


def test_tipo_de_otro_rol_no_existe(cliente, entrar, bd):
    respuesta = cliente.put(f"/notificaciones/configuracion/{id_tipo(bd, 'Resumen semanal')}",
                            headers=entrar("ana@voyage.test"), json={"activa": False})
    assert respuesta.status_code == 404