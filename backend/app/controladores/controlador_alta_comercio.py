import re
from datetime import datetime

from app.persistencia.comercio_dao import ComercioDao
from app.servicios_externos.servicio_pago import ServicioPago

FORMATO_MAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PESOS_CUIT = [5, 4, 3, 2, 7, 6, 5, 4, 3, 2]
OBLIGATORIOS = {
    "razon_social": "Razón social",
    "cuit": "CUIT",
    "mail_facturacion": "Correo para facturas",
    "telefono": "Teléfono",
    "domicilio_fiscal": "Domicilio fiscal",
}


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorAltaComercio:

    def __init__(self):
        self.comercio_dao = ComercioDao()
        self.servicio_pago = ServicioPago()

    def buscar_locales(self, texto):
        texto = texto.strip()
        if len(texto) < 2:
            return []
        return self.comercio_dao.buscar_locales(texto)

    def seleccionar_local(self, id_usuario, id_poi):
        if self.comercio_dao.tiene_comercio(id_usuario):
            raise ErrorCasoDeUso("comercio", "Ya tenés un comercio registrado")
        local = self.comercio_dao.get_local(id_poi)
        if local is None:
            raise ErrorCasoDeUso("local", "El local no existe")
        if self.comercio_dao.local_vinculado(id_poi):
            raise ErrorCasoDeUso("1.b", "El local ya está vinculado a un comercio")
        return {
            "local": local,
            "categorias_comerciales": self.comercio_dao.get_categorias_activas(),
            "planes_comerciales": self.comercio_dao.get_planes(),
        }

    def solicitar_alta(self, id_usuario, datos):
        formulario = self.seleccionar_local(id_usuario, datos["id_poi"])

        faltantes = [etiqueta for campo, etiqueta in OBLIGATORIOS.items() if not datos[campo].strip()]
        if faltantes:
            raise ErrorCasoDeUso("2.c", "Datos obligatorios incompletos", faltantes)
        if not FORMATO_MAIL.match(datos["mail_facturacion"].strip()):
            raise ErrorCasoDeUso("2.c", "Formato de correo inválido", ["Correo para facturas"])

        cuit = self.normalizar_cuit(datos["cuit"])
        if cuit is None:
            raise ErrorCasoDeUso("2.a", "CUIT inválido")
        if self.comercio_dao.existe_cuit(cuit):
            raise ErrorCasoDeUso("2.a", "CUIT ya registrado")

        if not datos["acepta_contrato"]:
            raise ErrorCasoDeUso("2.b", "Debe aceptar el contrato comercial")

        categorias = {c["id_categoria_com"] for c in formulario["categorias_comerciales"]}
        planes = {p["id_plan"]: p for p in formulario["planes_comerciales"]}
        if datos["id_categoria_com"] not in categorias or datos["id_plan"] not in planes:
            raise ErrorCasoDeUso("2.c", "Datos obligatorios incompletos")

        plan = planes[datos["id_plan"]]
        razon_social = " ".join(datos["razon_social"].split())
        respuesta_mp = self.servicio_pago.cobrar(f"{plan['nombre']} - {razon_social}", plan["precio"])
        estado_pago = respuesta_mp["estado_pago"]

        if estado_pago == "Rechazado":
            raise ErrorCasoDeUso("4.a", "Mercado Pago rechazó el pago. No se registró la solicitud")

        datos_comercio = {
            **datos,
            "cuit": cuit,
            "razon_social": razon_social,
            "domicilio_fiscal": datos["domicilio_fiscal"].strip(),
            "mail_facturacion": datos["mail_facturacion"].strip().lower(),
            "telefono": datos["telefono"].strip(),
        }
        pago = {**respuesta_mp, "importe": plan["precio"]}
        self.comercio_dao.registrar_alta(datos_comercio, id_usuario, datetime.now(), pago)

        if estado_pago == "Pendiente":
            return {
                "razon_social": razon_social,
                "estado_pago": estado_pago,
                "mensaje": "El pago está pendiente de acreditación. La solicitud se enviará a revisión cuando Mercado Pago confirme el pago",
            }
        return {"razon_social": razon_social, "estado_pago": estado_pago, "mensaje": "Solicitud enviada a revisión"}

    def normalizar_cuit(self, cuit):
        numeros = re.sub(r"[\s-]", "", cuit)
        if not re.fullmatch(r"\d{11}", numeros):
            return None
        resto = 11 - sum(int(n) * p for n, p in zip(numeros, PESOS_CUIT)) % 11
        verificador = 0 if resto == 11 else 9 if resto == 10 else resto
        if verificador != int(numeros[10]):
            return None
        return f"{numeros[:2]}-{numeros[2:10]}-{numeros[10]}"