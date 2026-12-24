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


def canjear(bd, id_promocion, mail, codigo, dias_atras=1):
    bd("INSERT INTO CANJES (codigo_temporal, estado_canje, fecha, cuit, id_promocion, id_usuario) "
       "SELECT %s, 'Utilizado', DATE_SUB(NOW(), INTERVAL %s DAY), p.cuit, p.id_promocion, u.id_usuario "
       "FROM PROMOCIONES p, USUARIOS u WHERE p.id_promocion = %s AND u.mail = %s",
       (codigo, dias_atras, id_promocion, mail))


def ver(cliente, cabecera):
    return cliente.get("/comercios/clientes/perfiles", headers=cabecera)


def test_con_pocos_clientes_no_muestra_perfiles(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    crear_viajeros(bd, 3)
    for i in range(3):
        canjear(bd, id_promocion, f"cliente{i}@voyage.test", f"P-{i}")
    datos = ver(cliente, cabecera).json()
    assert datos["clientes"] == 3 and datos["segmentos"] == [] and datos["sugerencia"] is None
    assert datos["minimo"] == 5


def test_muestra_de_que_perfiles_son_los_clientes(cliente, entrar, bd):
    cabecera, id_promocion = con_promocion(cliente, entrar, bd)
    crear_viajeros(bd, 9)
    for i in (0, 3, 6, 1, 4, 2):
        canjear(bd, id_promocion, f"cliente{i}@voyage.test", f"P-{i}")
    canjear(bd, id_promocion, "cliente0@voyage.test", "P-otra")
    canjear(bd, id_promocion, "cliente7@voyage.test", "P-vieja", dias_atras=120)
    datos = ver(cliente, cabecera).json()
    assert datos["clientes"] == 6 and datos["canjes"] == 7
    primero = datos["segmentos"][0]
    assert primero["nombre"].startswith("Culturales") and primero["clientes"] == 3 and primero["porcentaje"] == 50
    assert primero["canjes"] == 4
    assert sum(s["clientes"] for s in datos["segmentos"]) + datos["sin_perfil"] == 6
    assert "culturales" in datos["sugerencia"]
    assert all("ids" not in s for s in datos["segmentos"])


def test_solo_lo_ve_el_comercio(cliente, entrar):
    assert cliente.get("/comercios/clientes/perfiles", headers=entrar("ana@voyage.test")).status_code == 403
    assert cliente.get("/comercios/clientes/perfiles").status_code == 401


def test_el_panel_del_admin_no_expone_ids(cliente, entrar, bd):
    crear_viajeros(bd, 9)
    perfiles = cliente.get("/admin/panel", headers=entrar("andres@voyage.test")).json()["perfiles"]
    assert perfiles["segmentos"] and all("ids" not in s for s in perfiles["segmentos"])