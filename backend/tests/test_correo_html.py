from email.message import EmailMessage

from app import config
from app.servicios_externos.servicio_correo import ServicioCorreo

ENVIAR_REAL = ServicioCorreo.enviar


def capturar(monkeypatch):
    enviados = []
    monkeypatch.setattr(ServicioCorreo, "enviar", ENVIAR_REAL)
    monkeypatch.setattr(config, "SMTP_USUARIO", "voyage@test.com")

    class ServidorFalso:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def starttls(self):
            pass

        def login(self, usuario, contrasenia):
            pass

        def send_message(self, mensaje):
            enviados.append(mensaje)

    monkeypatch.setattr("app.servicios_externos.servicio_correo.smtplib.SMTP", ServidorFalso)
    return enviados


def partes(mensaje: EmailMessage):
    texto = mensaje.get_body(preferencelist=("plain",)).get_content()
    html = mensaje.get_body(preferencelist=("html",)).get_content()
    return texto, html


def test_el_correo_lleva_texto_y_html_con_el_boton(monkeypatch):
    enviados = capturar(monkeypatch)
    servicio = ServicioCorreo()
    servicio.enviar_verificacion("a@b.com", "Ana", "http://localhost:8081/?verificar=abc")
    texto, html = partes(enviados[0])
    assert "http://localhost:8081/?verificar=abc" in texto
    assert 'href="http://localhost:8081/?verificar=abc"' in html
    assert "Activar mi cuenta" in html and "#4e1a1c" in html


def test_los_datos_del_usuario_se_escapan_en_el_html(monkeypatch):
    enviados = capturar(monkeypatch)
    ServicioCorreo().enviar_alerta_inicio("a@b.com", "<script>alert(1)</script>", "Chrome en Windows", "190.1.2.x", "24/12/2026", "http://x/?no_fui_yo=t")
    texto, html = partes(enviados[0])
    assert "<script>" not in html
    assert "&lt;script&gt;" in html
    assert "Chrome en Windows" in html and "Si no fuiste vos" in texto


def test_el_correo_simulado_sigue_mostrando_texto(monkeypatch, capsys):
    monkeypatch.setattr(ServicioCorreo, "enviar", ENVIAR_REAL)
    monkeypatch.setattr(config, "SMTP_USUARIO", "")
    ServicioCorreo().enviar_recuperacion("a@b.com", "Ana", "http://x/?recuperar=t")
    salida = capsys.readouterr().out
    assert "[CORREO SIMULADO]" in salida and "http://x/?recuperar=t" in salida and "<html" not in salida