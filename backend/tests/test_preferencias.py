def test_obtener_preferencias(cliente, entrar):
    datos = cliente.get("/preferencias", headers=entrar("victor@voyage.test")).json()
    assert len(datos["categorias"]) == 4


def test_registrar_preferencias(cliente, entrar):
    cabecera = entrar("victor@voyage.test")
    categorias = cliente.get("/preferencias", headers=cabecera).json()["categorias"]
    seleccion = [{"id_categoria": c["id_categoria"], "nivel_importancia": "Alto"} for c in categorias[:3]]
    respuesta = cliente.post("/preferencias", headers=cabecera, json={"seleccion_intereses": seleccion, "presupuesto_diario": "Medio", "ritmo_viaje": "Moderado", "edad": 30})
    assert respuesta.status_code == 200
    assert cliente.post("/sesion", json={"mail": "victor@voyage.test", "contrasenia": "Prueba123"}).json()["pantalla"] == "planificacion"


def test_3a_menos_de_3_categorias(cliente, entrar):
    cabecera = entrar("victor@voyage.test")
    categorias = cliente.get("/preferencias", headers=cabecera).json()["categorias"]
    seleccion = [{"id_categoria": c["id_categoria"], "nivel_importancia": "Alto"} for c in categorias[:2]]
    respuesta = cliente.post("/preferencias", headers=cabecera, json={"seleccion_intereses": seleccion, "presupuesto_diario": "Medio", "ritmo_viaje": "Moderado", "edad": 30})
    assert respuesta.json()["detail"]["codigo"] == "3.a"