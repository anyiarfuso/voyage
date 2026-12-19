import os
import re
import secrets
import uuid

from app import config
from app.dominio.sesion import Sesion
from app.persistencia.usuario_dao import UsuarioDao
from app.utilidades import limpiar_imagen
from app.servicios_externos.servicio_correo import ErrorCorreo, ServicioCorreo

FORMATO_MAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
FORMATO_DNI = re.compile(r"^\d{7,8}$")
FORMATO_TELEFONO = re.compile(r"^\+?[\d\s-]{6,30}$")
TIPOS_FOTO = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}
TAMANIO_MAXIMO_FOTO = 5 * 1024 * 1024

class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorCuenta:

    def __init__(self):
        self.usuario_dao = UsuarioDao()
        self.servicio_correo = ServicioCorreo()

    def obtener_datos_personales(self, id_usuario):
        return self.usuario_dao.get_datos_personales(id_usuario)

    def modificar_datos_personales(self, id_usuario, cambios):
        datos = {
            "nombre_completo": " ".join(cambios["nombre_completo"].split()),
            "mail": cambios["mail"].strip().lower(),
            "dni": self.opcional(cambios["dni"]),
            "telefono": self.opcional(cambios["telefono"]),
            "telefono_emergencia": self.opcional(cambios["telefono_emergencia"]),
        }
        if datos["dni"]:
            datos["dni"] = datos["dni"].replace(".", "")

        if not datos["nombre_completo"] or not datos["mail"]:
            raise ErrorCasoDeUso("2.c", "Datos obligatorios incompletos")
        invalidos = []
        if not FORMATO_MAIL.match(datos["mail"]):
            invalidos.append("Correo electrónico")
        if datos["dni"] and not FORMATO_DNI.match(datos["dni"]):
            invalidos.append("DNI")
        if datos["telefono"] and not FORMATO_TELEFONO.match(datos["telefono"]):
            invalidos.append("Teléfono")
        if datos["telefono_emergencia"] and not FORMATO_TELEFONO.match(datos["telefono_emergencia"]):
            invalidos.append("Contacto de emergencia")
        if invalidos:
            raise ErrorCasoDeUso("2.c", "Formato inválido", invalidos)

        actuales = self.usuario_dao.get_datos_personales(id_usuario)
        cambio_mail = datos["mail"] != actuales["mail"]
        if cambio_mail and self.usuario_dao.mail_de_otra_cuenta(datos["mail"], id_usuario):
            raise ErrorCasoDeUso("2.b.1.a", "Correo ya registrado")

        self.usuario_dao.actualizar_datos_personales(id_usuario, datos)

        if cambio_mail:
            try:
                self.servicio_correo.enviar_aviso_cambio_correo(
                    actuales["mail"], datos["nombre_completo"], datos["mail"]
                )
            except ErrorCorreo:
                pass

        return {"mensaje": "Cambios guardados", "datos_personales": self.usuario_dao.get_datos_personales(id_usuario)}

    def cambiar_contrasenia(self, id_usuario, rol, actual, nueva, repeticion):
        if not self.usuario_dao.contrasenia_correcta(id_usuario, actual):
            raise ErrorCasoDeUso("2.a", "La contraseña actual es incorrecta")
        faltantes = []
        if len(nueva) < 8:
            faltantes.append("Al menos 8 caracteres")
        if not any(c.isupper() for c in nueva) or not any(c.isdigit() for c in nueva):
            faltantes.append("Una mayúscula y un número")
        if faltantes:
            raise ErrorCasoDeUso("2.b", "La contraseña no cumple los requisitos", faltantes)
        if nueva != repeticion:
            raise ErrorCasoDeUso("2.c", "Las contraseñas no coinciden")
        self.usuario_dao.actualizar_contrasenia(id_usuario, nueva)
        ses = Sesion.create(id_usuario, rol)
        return {"mensaje": "Tu contraseña fue actualizada", "token_sesion": ses.generar_token()}

    def cambiar_foto(self, id_usuario, tipo, contenido):
        if tipo not in TIPOS_FOTO or not contenido or len(contenido) > TAMANIO_MAXIMO_FOTO:
            raise ErrorCasoDeUso("2.c", "Formato inválido", ["Foto de perfil"])
        imagen = limpiar_imagen(contenido)
        if imagen is None:
            raise ErrorCasoDeUso("2.c", "Formato inválido", ["Foto de perfil"])
        contenido, extension = imagen
        nombre = f"{uuid.uuid4().hex}.{extension}"
        with open(os.path.join(config.CARPETA_FOTOS, nombre), "wb") as archivo:
            archivo.write(contenido)
        self.usuario_dao.actualizar_foto(id_usuario, f"fotos/{nombre}")
        return {"foto_perfil": f"fotos/{nombre}"}
    def eliminar_foto(self, id_usuario):
        self.usuario_dao.actualizar_foto(id_usuario, None)
        return {"foto_perfil": None}
    def verificar_eliminacion(self, id_usuario, rol):
        if rol == "Administrador":
            raise ErrorCasoDeUso("rol", "Esta función es solo para viajeros y comercios")
        estado = self.usuario_dao.get_impedimentos_eliminacion(id_usuario)
        impedimentos = []
        if estado["deudas"]:
            impedimentos.append({"codigo": "1.a", "motivo": "Tenés pagos pendientes en un viaje grupal",
                                 "opcion": "Ir a las cuentas del viaje"})
        if estado["viaje_grupal"]:
            impedimentos.append({"codigo": "1.b", "motivo": "Tenés un viaje grupal en curso como creador",
                                 "opcion": "Cancelar el viaje"})
        if estado["alianza_comercial"]:
            impedimentos.append({"codigo": "1.c", "motivo": "Tenés una alianza comercial activa",
                                 "opcion": "Dar de baja la alianza comercial"})
        return {
            "impedimentos": impedimentos,
            "aviso_eliminacion": [
                "Se borrarán tu nombre, correo, DNI, teléfonos, foto y contraseña",
                "Tu participación en viajes grupales quedará como Usuario eliminado",
            ],
            "suscripcion_activa": estado["suscripcion_activa"],
        }

    def eliminar_cuenta(self, id_usuario, rol, contrasenia):
        verificacion = self.verificar_eliminacion(id_usuario, rol)
        if verificacion["impedimentos"]:
            raise ErrorCasoDeUso("impedimentos", verificacion["impedimentos"][0]["motivo"],
                                 [i["motivo"] for i in verificacion["impedimentos"]])
        if not self.usuario_dao.contrasenia_correcta(id_usuario, contrasenia):
            raise ErrorCasoDeUso("2.b", "Contraseña incorrecta")

        actuales = self.usuario_dao.get_datos_personales(id_usuario)
        self.usuario_dao.eliminar_datos_personales(
            id_usuario, f"eliminado-{id_usuario}@voyage.invalid", secrets.token_hex(32)
        )
        try:
            self.servicio_correo.enviar_confirmacion_eliminacion(actuales["mail"], actuales["nombre_completo"])
        except ErrorCorreo:
            pass
        return {"mensaje": "Tu cuenta de Voyage fue eliminada"}
    def opcional(self, valor):
        valor = (valor or "").strip()
        return valor or None