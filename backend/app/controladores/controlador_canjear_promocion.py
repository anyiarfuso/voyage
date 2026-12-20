import math
import secrets
import time
import unicodedata
from datetime import date, datetime, timedelta

from app.persistencia.canje_dao import CanjeDao
from app.persistencia.itinerario_dao import ItinerarioDao
from app.persistencia.promocion_dao import PromocionDao

VALIDEZ_CODIGO = timedelta(hours=24)
ALFABETO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
LARGO_CODIGO = 6
MAX_INTENTOS = 20
VENTANA_SEGUNDOS = 15 * 60
CANTIDAD_ULTIMOS = 10
intentos_validacion = {}


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


def texto_beneficio(p):
    if p["tipo_beneficio"] == "Porcentaje":
        return f"{float(p['porcentaje_descuento']):g}% off"
    if p["tipo_beneficio"] == "2x1":
        return "2x1"
    return f"$ {float(p['monto_descuento']):,.0f} off".replace(",", ".")


def prefijo(nombre):
    letras = "".join(c for c in unicodedata.normalize("NFD", nombre or "") if c.isalpha() and c.isascii())
    return (letras[:3] or "VYG").upper().ljust(3, "X")


class ControladorCanjearPromocion:

    def __init__(self):
        self.canje_dao = CanjeDao()
        self.itinerario_dao = ItinerarioDao()
        self.promocion_dao = PromocionDao()

    def promociones_del_itinerario(self, id_usuario, id_itinerario):
        itinerario = self.itinerario_dao.get_itinerario(id_itinerario)
        visible = itinerario is not None and (
            itinerario["id_usuario_creador"] == id_usuario
            or (itinerario["id_grupo"] is not None
                and id_usuario in self.itinerario_dao.get_integrantes(itinerario["id_grupo"]))
        )
        if not visible:
            raise ErrorCasoDeUso("itinerario", "El itinerario no existe")
        resultado = {}
        for p in self.canje_dao.promociones_del_itinerario(id_itinerario, date.today()):
            resultado.setdefault(str(p["id_actividad"]), []).append({
                "cuit": p["cuit"],
                "id_promocion": p["id_promocion"],
                "titulo_promo": p["titulo_promo"],
                "beneficio": texto_beneficio(p),
            })
        return resultado

    def detalle(self, id_usuario, cuit, id_promocion):
        promocion = self.promocion_disponible(cuit, id_promocion)
        pendiente = self.canje_dao.get_pendiente(id_usuario, cuit, id_promocion, datetime.now() - VALIDEZ_CODIGO)
        return {
            "cuit": promocion["cuit"],
            "id_promocion": promocion["id_promocion"],
            "titulo_promo": promocion["titulo_promo"],
            "descripcion": promocion["descripcion"],
            "tipo_beneficio": promocion["tipo_beneficio"],
            "beneficio": texto_beneficio(promocion),
            "compra_minima": promocion["compra_minima"],
            "dias_validos": promocion["dias_validos"].split(",") if promocion["dias_validos"] else [],
            "fecha_fin": promocion["fecha_fin"],
            "nombre_local": promocion["nombre_local"],
            "direccion": promocion["direccion_fisica"],
            "vigente": self.esta_vigente(promocion),
            "codigo_pendiente": self.codigo(pendiente) if pendiente else None,
        }

    def emitir_codigo(self, id_usuario, cuit, id_promocion):
        promocion = self.promocion_disponible(cuit, id_promocion)
        if not self.esta_vigente(promocion):
            raise ErrorCasoDeUso("2.a", "Promoción vencida")
        ahora = datetime.now().replace(microsecond=0)
        resultado, canje = self.canje_dao.emitir(
            cuit, id_promocion, id_usuario, ahora, ahora - VALIDEZ_CODIGO,
            lambda: f"{prefijo(promocion['nombre_local'])}-{''.join(secrets.choice(ALFABETO) for _ in range(LARGO_CODIGO))}",
        )
        if resultado == "agotada":
            raise ErrorCasoDeUso("2.a", "Sin canjes disponibles")
        respuesta = self.codigo(canje)
        respuesta["ya_existia"] = resultado == "existente"
        respuesta["mensaje"] = "Ya tenías un código pendiente para esta promoción" if respuesta["ya_existia"] else "Código generado"
        return respuesta

    def validar_codigo(self, id_usuario, codigo):
        comercio = self.verificar_comercio(id_usuario)
        self.verificar_intentos(id_usuario)
        codigo = "".join(codigo.split()).upper()
        resultado, canje = self.canje_dao.validar(comercio["cuit"], codigo, datetime.now() - VALIDEZ_CODIGO)
        if resultado == "invalido":
            intentos_validacion.setdefault(id_usuario, []).append(time.time())
            raise ErrorCasoDeUso("3.a", "Código inválido")
        if resultado == "utilizado":
            raise ErrorCasoDeUso("3.b", "Código ya utilizado")
        if resultado == "vencido":
            raise ErrorCasoDeUso("3.c", "Código vencido")
        return {
            "resultado": "Código válido",
            "codigo_temporal": codigo,
            "titulo_promo": canje["titulo_promo"],
            "beneficio": texto_beneficio(canje),
            "descripcion": canje["descripcion"],
            "compra_minima": canje["compra_minima"],
            "dias_validos": canje["dias_validos"].split(",") if canje["dias_validos"] else [],
        }

    def ultimos_canjes(self, id_usuario):
        comercio = self.verificar_comercio(id_usuario)
        canjes = self.canje_dao.ultimos_canjes(comercio["cuit"], datetime.now() - VALIDEZ_CODIGO, CANTIDAD_ULTIMOS)
        return {
            "nombre_local": comercio["nombre_local"],
            "canjes": [{
                "codigo_temporal": c["codigo_temporal"],
                "titulo_promo": c["titulo_promo"],
                "fecha": c["fecha"],
                "estado": c["estado_canje"],
            } for c in canjes],
        }

    def promocion_disponible(self, cuit, id_promocion):
        promocion = self.canje_dao.get_promocion(cuit, id_promocion, date.today())
        if (promocion is None or not promocion["visible"] or promocion["estado_solicitud"] != "Aprobada"
                or not promocion["suscripcion_activa"]):
            raise ErrorCasoDeUso("promocion", "La promoción no está disponible")
        return promocion

    def esta_vigente(self, promocion):
        hoy = date.today()
        return promocion["estado"] in ("Activa", "Programada") and promocion["fecha_inicio"] <= hoy <= promocion["fecha_fin"]

    def codigo(self, canje):
        return {"codigo_temporal": canje["codigo_temporal"], "vencimiento": canje["fecha"] + VALIDEZ_CODIGO}

    def verificar_comercio(self, id_usuario):
        comercio = self.promocion_dao.get_comercio(id_usuario)
        if comercio is None:
            raise ErrorCasoDeUso("comercio", "Todavía no registraste tu comercio")
        if comercio["estado_solicitud"] != "Aprobada":
            raise ErrorCasoDeUso("aprobacion", "Tu solicitud de alta todavía no fue aprobada")
        if comercio["estado_suscripcion"] != "Activa" or (
            comercio["vencimiento_suscripcion"] is not None and comercio["vencimiento_suscripcion"] < date.today()
        ):
            raise ErrorCasoDeUso("suscripcion", "Suscripción no activa")
        return comercio

    def verificar_intentos(self, id_usuario):
        ahora = time.time()
        recientes = [t for t in intentos_validacion.get(id_usuario, []) if ahora - t < VENTANA_SEGUNDOS]
        if recientes:
            intentos_validacion[id_usuario] = recientes
        else:
            intentos_validacion.pop(id_usuario, None)
        if len(recientes) >= MAX_INTENTOS:
            minutos = math.ceil((VENTANA_SEGUNDOS - (ahora - recientes[0])) / 60)
            raise ErrorCasoDeUso("intentos", f"Demasiados intentos. Probá de nuevo en {minutos} minutos")