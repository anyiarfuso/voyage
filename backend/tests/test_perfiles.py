from app.perfiles import armar_vector, segmentar

CATEGORIAS = ["Cultura", "Gastronomía", "Vida nocturna", "Naturaleza"]
ARQUETIPOS = [
    {"Cultura": "Muy alto", "Gastronomía": "Bajo"},
    {"Naturaleza": "Muy alto"},
    {"Vida nocturna": "Muy alto", "Gastronomía": "Alto"},
]


def viajero(preferencias, actividades=None, premium=False, presupuesto="Medio", ritmo="Moderado", viajes=0, grupales=0):
    return {"preferencias": preferencias, "actividades": actividades or {}, "presupuesto": presupuesto, "ritmo": ritmo,
            "viajes": viajes, "viajes_grupales": grupales, "premium": premium}


def poblacion(cantidad=30):
    return [viajero(dict(ARQUETIPOS[i % 3]), premium=i % 5 == 0) for i in range(cantidad)]


def test_encuentra_los_grupos_y_los_nombra():
    resultado = segmentar(poblacion(), CATEGORIAS)
    assert resultado["k"] == 3 and resultado["silhouette"] > 0.5
    assert sorted(s["nombre"] for s in resultado["segmentos"]) == ["Amantes de la naturaleza", "Culturales", "Nocturnos"]
    assert all(s["cantidad"] == 10 and s["porcentaje"] == 33 for s in resultado["segmentos"])
    assert resultado["analizados"] == 30 and resultado["sin_datos"] == 0


def test_es_reproducible():
    assert segmentar(poblacion(), CATEGORIAS) == segmentar(poblacion(), CATEGORIAS)


def test_rasgos_y_premium_por_segmento():
    resultado = segmentar(poblacion(), CATEGORIAS)
    culturales = next(s for s in resultado["segmentos"] if s["nombre"] == "Culturales")
    assert culturales["rasgos"][0] == "Cultura 100%"
    assert "Presupuesto medio" in culturales["rasgos"] and "Ritmo moderado" in culturales["rasgos"]
    assert 0 <= culturales["premium"] <= 100


def test_combina_preferencias_y_actividades():
    solo_preferencias = armar_vector(viajero({"Cultura": "Alto"}), CATEGORIAS)
    con_actividades = armar_vector(viajero({"Cultura": "Alto"}, {"Naturaleza": 4}), CATEGORIAS)
    solo_actividades = armar_vector(viajero({}, {"Naturaleza": 3, "Cultura": 1}), CATEGORIAS)
    assert solo_preferencias[0] == 0.75
    assert con_actividades[0] == 0.375 and con_actividades[3] == 0.5
    assert solo_actividades[3] == 0.75


def test_sin_datos_suficientes_no_segmenta():
    resultado = segmentar(poblacion(4) + [viajero({})], CATEGORIAS)
    assert resultado["segmentos"] == [] and resultado["k"] is None
    assert resultado["analizados"] == 4 and resultado["sin_datos"] == 1


def test_el_panel_muestra_los_perfiles(cliente, entrar, bd):
    vacio = cliente.get("/admin/panel", headers=entrar("andres@voyage.test")).json()["perfiles"]
    assert vacio["segmentos"] == [] and vacio["minimo"] == 6
    clave = bd("SELECT contrasenia FROM USUARIOS WHERE mail = 'ana@voyage.test'")[0]["contrasenia"]
    for i in range(9):
        categoria = ["Cultura", "Naturaleza", "Vida nocturna"][i % 3]
        bd("INSERT INTO USUARIOS (nombre_completo, contrasenia, mail, estado_usuario, rol) VALUES (%s, %s, %s, 'Activo', 'Viajero')",
           (f"Perfil {i}", clave, f"perfil{i}@voyage.test"))
        bd("INSERT INTO PREFERENCIAS_USUARIO (id_usuario, id_preferencia, preferencia, tipo_preferencia, valor, id_categoria) "
           "SELECT u.id_usuario, 1, c.nombre_categoria, 'Categoría de interés', 'Muy alto', c.id_categoria "
           "FROM USUARIOS u, CATEGORIAS c WHERE u.mail = %s AND c.nombre_categoria = %s", (f"perfil{i}@voyage.test", categoria))
    perfiles = cliente.get("/admin/panel", headers=entrar("andres@voyage.test")).json()["perfiles"]
    assert perfiles["k"] is not None and len(perfiles["segmentos"]) >= 2
    assert sum(s["cantidad"] for s in perfiles["segmentos"]) == perfiles["analizados"]
    informe = cliente.get("/admin/panel/informe", headers=entrar("andres@voyage.test"))
    assert informe.status_code == 200 and b"Perfiles de viajeros" in informe.content