from datetime import datetime

from app.controladores.controlador_modificar_itinerario import (
    ControladorModificarItinerario, ErrorCasoDeUso, a_minutos, a_texto,
)
from app.persistencia.voto_dao import VotoDao


class ControladorRegistrarVoto(ControladorModificarItinerario):

    def __init__(self):
        super().__init__()
        self.voto_dao = VotoDao()

    def preparar(self, id_usuario, id_itinerario):
        itinerario = self.itinerario_visible(id_usuario, id_itinerario)
        if itinerario["id_grupo"] is None:
            raise ErrorCasoDeUso("precondicion", "Solo se vota en viajes grupales")
        return itinerario

    def recuento(self, actividad):
        a_favor, en_contra = actividad["a_favor"], actividad["en_contra"]
        total = a_favor + en_contra
        return {
            "a_favor": a_favor,
            "en_contra": en_contra,
            "porcentaje_aprobacion": round(a_favor * 100 / total) if total else 0,
        }

    def resumen(self, actividad, ahora):
        return {
            "id_actividad": actividad["id_actividad"],
            "nombre": actividad["nombre"],
            "fecha": actividad["fecha"],
            "dia": actividad["dia"],
            "hora_inicio_prevista": a_texto(a_minutos(actividad["hora_inicio_prevista"])),
            "fecha_cierre_votacion": actividad["fecha_cierre_votacion"],
            "abierta": actividad["estado"] == "En votación" and actividad["fecha_cierre_votacion"] > ahora,
            "estado": actividad["estado"],
            "recuento": self.recuento(actividad),
        }

    def votaciones(self, id_usuario, id_itinerario):
        self.preparar(id_usuario, id_itinerario)
        ahora = datetime.now()
        return [self.resumen(a, ahora) for a in self.voto_dao.get_abiertas(id_itinerario, ahora)]

    def panel(self, id_usuario, id_itinerario, id_actividad):
        itinerario = self.preparar(id_usuario, id_itinerario)
        actividad = self.voto_dao.get_actividad(id_itinerario, id_actividad)
        if actividad is None or actividad["estado"] is None:
            raise ErrorCasoDeUso("actividad", "La actividad no está en votación")
        votos = self.voto_dao.get_votos(id_actividad)
        mio = next((v for v in votos if v["id_usuario"] == id_usuario), None)
        return {
            **self.resumen(actividad, datetime.now()),
            "nombre_grupo": itinerario["nombre_grupo"],
            "descripcion": actividad["descripcion"],
            "mi_voto": {"valor_voto": mio["valor_voto"], "comentario": mio["comentario"]} if mio else None,
            "votos": [
                {
                    "nombre_completo": v["nombre_completo"],
                    "valor_voto": v["valor_voto"],
                    "comentario": v["comentario"],
                    "es_mio": v["id_usuario"] == id_usuario,
                }
                for v in votos
            ],
        }

    def votar(self, id_usuario, id_itinerario, id_actividad, valor, comentario):
        if self.preparar(id_usuario, id_itinerario)["estado"] == "Cancelado":
            raise ErrorCasoDeUso("precondicion", "El viaje fue cancelado")
        actividad = self.voto_dao.get_actividad(id_itinerario, id_actividad)
        if actividad is None or actividad["estado"] is None:
            raise ErrorCasoDeUso("actividad", "La actividad no está en votación")
        comentario = (comentario or "").strip() or None
        resultado = self.voto_dao.registrar(id_itinerario, id_actividad, id_usuario, valor, comentario, datetime.now())
        if resultado == "cerrada":
            raise ErrorCasoDeUso("3.b", "La votación de esta actividad ya está cerrada")
        actualizada = self.voto_dao.get_actividad(id_itinerario, id_actividad)
        return {
            "mensaje": "Voto actualizado" if resultado == "reemplazado" else "Voto registrado",
            "id_actividad": id_actividad,
            "recuento": self.recuento(actualizada),
        }

    def decidir(self, votacion):
        a_favor, en_contra = votacion["a_favor"], votacion["en_contra"]
        if a_favor > en_contra:
            return "Aprobada"
        if a_favor == en_contra and a_favor > 0 and votacion["voto_creador"] == "A favor":
            return "Aprobada"
        return "Rechazada"

    def cerrar_vencidas(self, ahora):
        cerradas = 0
        for votacion in self.voto_dao.get_vencidas(ahora):
            estado = self.decidir(votacion)
            itinerario = self.itinerario_dao.get_itinerario(votacion["id_itinerario"])
            secuencia, distancia, tiempo = None, None, None
            if estado == "Rechazada":
                dia = next(d for d in self.itinerario_dao.get_dias(votacion["id_itinerario"]) if d["fecha"] == votacion["fecha"])
                quedan = [a for a in dia["actividades"] if a["id_actividad"] != votacion["id_actividad"]]
                secuencia = [(a["id_actividad"], orden) for orden, a in enumerate(quedan, start=1)]
                distancia, tiempo = 0, 0
                for anterior, siguiente in zip(quedan, quedan[1:]):
                    traslado = self.traslado(anterior, siguiente)
                    distancia += traslado["km"]
                    tiempo += traslado["minutos"]
                distancia = round(distancia, 2)
                aviso = (f"{votacion['nombre']} fue rechazada ({votacion['a_favor']} a favor, "
                         f"{votacion['en_contra']} en contra) y se quitó del itinerario")
            else:
                aviso = (f"{votacion['nombre']} quedó aprobada ({votacion['a_favor']} a favor, "
                         f"{votacion['en_contra']} en contra)")
            titulo = f"Votación cerrada en {itinerario['nombre_grupo']}"[:100]
            integrantes = set(self.itinerario_dao.get_integrantes(itinerario["id_grupo"])) | {itinerario["id_usuario_creador"]}
            avisos = [(u, titulo, aviso, ahora) for u in sorted(integrantes)]
            if self.voto_dao.cerrar(votacion["id_itinerario"], votacion["fecha"], votacion["id_actividad"], estado,
                                    secuencia, distancia, tiempo, avisos):
                cerradas += 1
        return {"votaciones_cerradas": cerradas}