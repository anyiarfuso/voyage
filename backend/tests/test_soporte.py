import io

from PIL import Image


def imagen_png():
    salida = io.BytesIO()
    Image.new("RGB", (10, 10), (0, 0, 200)).save(salida, "PNG")
    return salida.getvalue()


def test_formulario_solo_para_viajeros(cliente, entrar):
    formulario = cliente.get("/soporte/formulario", headers=entrar("ana@voyage.test")).json()
    assert formulario["mail"] == "ana@voyage.test"
    assert "Otro" in formulario["motivos"]
    assert cliente.get("/soporte/formulario", headers=entrar("carla@voyage.test")).status_code == 403


def test_2a_datos_obligatorios(cliente, entrar):
    cabecera = entrar("ana@voyage.test")
    vacio = cliente.post("/soporte/consultas", headers=cabecera, data={"motivo": "", "mensaje": ""})
    largo = cliente.post("/soporte/consultas", headers=cabecera, data={"motivo": "Mi cuenta", "mensaje": "x" * 1001})
    assert vacio.json()["detail"]["opciones"] == ["Motivo", "Mensaje"]
    assert largo.json()["detail"]["opciones"] == ["Mensaje"]


def test_2b_adjunto_invalido(cliente, entrar):
    cabecera = entrar("ana@voyage.test")
    pdf = cliente.post("/soporte/consultas", headers=cabecera, data={"motivo": "Mi cuenta", "mensaje": "Hola"}, files={"adjunto": ("a.pdf", b"%PDF", "application/pdf")})
    falso = cliente.post("/soporte/consultas", headers=cabecera, data={"motivo": "Mi cuenta", "mensaje": "Hola"}, files={"adjunto": ("a.png", b"hola", "image/png")})
    assert pdf.json()["detail"]["codigo"] == "2.b"
    assert falso.json()["detail"]["codigo"] == "2.b"


def test_consulta_con_captura_y_aviso_al_administrador(cliente, entrar, bd):
    respuesta = cliente.post("/soporte/consultas", headers=entrar("ana@voyage.test"),
                             data={"motivo": "Problema con un pago", "mensaje": "Ver captura"},
                             files={"adjunto": ("captura.png", imagen_png(), "image/png")})
    assert respuesta.status_code == 200
    consulta = bd("SELECT * FROM CONSULTAS_SOPORTE")[0]
    assert consulta["estado"] == "Pendiente"
    assert consulta["adjunto"].endswith(".png")
    avisos = bd("SELECT n.mensaje, u.mail FROM NOTIFICACIONES n JOIN USUARIOS u ON u.id_usuario = n.id_usuario")
    assert avisos == [{"mensaje": "Ana Básica: Problema con un pago", "mail": "andres@voyage.test"}]
    assert bd("SELECT destino FROM NOTIFICACIONES")[0]["destino"] == f"consulta:{consulta['id_consulta']}"


def test_3a_administrador_con_avisos_desactivados(cliente, entrar, bd):
    tipo = bd("SELECT id_tipo FROM TIPOS_NOTIFICACION WHERE nombre = 'Mensajes de soporte'")[0]["id_tipo"]
    cliente.put(f"/notificaciones/configuracion/{tipo}", headers=entrar("andres@voyage.test"), json={"activa": False})
    assert cliente.post("/soporte/consultas", headers=entrar("ana@voyage.test"), data={"motivo": "Otro", "mensaje": "Hola"}).status_code == 200
    assert len(bd("SELECT * FROM CONSULTAS_SOPORTE")) == 1
    assert bd("SELECT * FROM NOTIFICACIONES") == []