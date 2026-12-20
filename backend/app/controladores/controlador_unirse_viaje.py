import math
import time
from datetime import date, datetime

from app.controladores.controlador_viaje_grupal import ControladorViajeGrupal
from app.persistencia.grupo_dao import GrupoDao
from app.persistencia.usuario_dao import UsuarioDao

MAX_INTENTOS = 10
VENTANA_SEGUNDOS = 15 * 60
intentos_codigo = {}


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorUnirseViaje:

    def __init__(self):
        self.grupo_dao = GrupoDao()
        self.usuario_dao = UsuarioDao()
        self.viaje_grupal = ControladorViajeGrupal()

    def mis_viajes(self, id_usuario):
        hoy = date.today()
        proximos, pasados = [], []
        for v in self.grupo_dao.listar_viajes(id_usuario):
            terminado = v["fecha_fin"] < hoy or v["estado"] == "Cancelado"
            if v["estado"] == "Cancelado":
                estado = "Cancelado"
            elif v["fecha_fin"] < hoy:
                estado = "Finalizado"
            elif v["en_votacion"] > 0:
                estado = "Votación abierta"
            else:
                estado = v["estado"]
            viaje = {
                "id_itinerario": v["id_itinerario"],
                "id_grupo": v["id_grupo"],
                "tipo": "Grupal" if v["id_grupo"] is not None else "Individual",
                "titulo": v["nombre_grupo"] or v["nombre_ciudad"],
                "ciudad": v["nombre_ciudad"],
                "fecha_inicio": v["fecha_inicio"],
                "fecha_fin": v["fecha_fin"],
                "estado": estado,
                "cant_dias": (v["fecha_fin"] - v["fecha_inicio"]).days + 1,
                "cant_actividades": v["cant_actividades"],
                "tiene_itinerario": v["cant_dias"] > 0,
                "integrantes": v["integrantes"][:4],
                "cant_integrantes": len(v["integrantes"]),
            }
            (pasados if terminado else proximos).append(viaje)
        pasados.reverse()
        return {"proximos": proximos, "pasados": pasados}

    def unirse(self, id_usuario, codigo):
        self.verificar_intentos(id_usuario)
        codigo = "".join(codigo.split()).upper()
        grupo = self.grupo_dao.get_por_codigo(codigo)
        if grupo is None:
            intentos_codigo.setdefault(id_usuario, []).append(time.time())
            raise ErrorCasoDeUso("2.a", "Código inexistente")
        if grupo["estado"] == "Cancelado" or grupo["fecha_fin"] < date.today():
            raise ErrorCasoDeUso("2.b", "El viaje ya no está disponible")
        if self.grupo_dao.es_integrante(grupo["id_grupo"], id_usuario):
            return self.respuesta(grupo, id_usuario, True)

        nombre = self.usuario_dao.get_one(id_usuario).nombre_completo
        titulo = f"Nuevo integrante en {grupo['nombre_grupo']}"[:100]
        mensaje = f"{nombre} se sumó al viaje. Ahora son {{cantidad}} integrantes."
        cantidad = self.grupo_dao.unirse(grupo["id_grupo"], id_usuario, grupo["id_usuario_creador"],
                                         titulo, mensaje, datetime.now())
        if cantidad is None:
            return self.respuesta(grupo, id_usuario, True)
        intentos_codigo.pop(id_usuario, None)
        return self.respuesta(grupo, id_usuario, False)

    def respuesta(self, grupo, id_usuario, ya_integrante):
        detalle = self.viaje_grupal.ver_grupo(grupo["id_grupo"], id_usuario)
        return {
            "ya_integrante": ya_integrante,
            "mensaje": "Ya integrás este viaje" if ya_integrante else f"Te sumaste a {grupo['nombre_grupo']}",
            "grupo": detalle,
        }

    def verificar_intentos(self, id_usuario):
        ahora = time.time()
        recientes = [t for t in intentos_codigo.get(id_usuario, []) if ahora - t < VENTANA_SEGUNDOS]
        if recientes:
            intentos_codigo[id_usuario] = recientes
        else:
            intentos_codigo.pop(id_usuario, None)
        if len(recientes) >= MAX_INTENTOS:
            minutos = math.ceil((VENTANA_SEGUNDOS - (ahora - recientes[0])) / 60)
            raise ErrorCasoDeUso("intentos", f"Demasiados intentos. Probá de nuevo en {minutos} minutos")