from datetime import date, datetime

from app.controladores.controlador_modificar_itinerario import (
    DIAS_SEMANA, DURACION_SIN_DATO, ULTIMO_MINUTO, ControladorModificarItinerario, ErrorCasoDeUso, a_minutos, a_texto,
)
from app.persistencia.propuesta_dao import PropuestaDao


class ControladorProponerActividad(ControladorModificarItinerario):

    def __init__(self):
        super().__init__()
        self.propuesta_dao = PropuestaDao()

    def lugares_para_proponer(self, id_usuario, id_itinerario, fecha, texto):
        self.preparar_propuesta(id_usuario, id_itinerario, fecha)
        return self.lugares_del_dia(id_itinerario, fecha, texto)

    def proponer(self, id_usuario, id_itinerario, fecha, id_poi, hora_inicio, cierre, comentario):
        itinerario, dia = self.preparar_propuesta(id_usuario, id_itinerario, fecha)
        poi = self.itinerario_dao.get_poi(id_poi)
        if poi is None or poi["id_ciudad"] != itinerario["id_ciudad"]:
            raise ErrorCasoDeUso("lugar", "El lugar no pertenece a la ciudad del viaje")
        actividades = [a for a in dia["actividades"] if a["estado"] != "Rechazada"]
        if any(a["id_poi"] == id_poi for a in actividades):
            raise ErrorCasoDeUso("2.a", "El lugar ya forma parte del día")

        horas, minutos = hora_inicio.split(":")
        inicio = int(horas) * 60 + int(minutos)
        duracion = poi["tiempo_prom_estimado"] or DURACION_SIN_DATO
        fin = inicio + duracion
        if fin > ULTIMO_MINUTO:
            raise ErrorCasoDeUso("hora", "La actividad tiene que terminar antes de la medianoche")
        horario = self.itinerario_dao.get_horarios(id_poi)
        dia_semana = DIAS_SEMANA[fecha.weekday()]
        conflicto = self.buscar_conflicto(inicio, fin, actividades, poi["nombre"], horario, dia_semana)
        if conflicto:
            mensaje, detalle = conflicto
            alternativas = self.alternativas(inicio, duracion, actividades, poi["nombre"], horario, dia_semana)
            raise ErrorCasoDeUso("3.a", mensaje, alternativas, detalle)

        if cierre.date() >= fecha:
            raise ErrorCasoDeUso("3.b", "La fecha de cierre debe ser anterior al día de la actividad")
        ahora = datetime.now().replace(second=0, microsecond=0)
        if cierre <= ahora:
            raise ErrorCasoDeUso("3.b", "La fecha de cierre tiene que ser posterior a este momento")

        nueva = {"id_actividad": None, "id_poi": id_poi, "latitud": poi["latitud"], "longitud": poi["longitud"]}
        horarios = [(a, a_minutos(a["hora_inicio_prevista"]), a_minutos(a["hora_fin_prevista"])) for a in dia["actividades"]]
        horarios.append((nueva, inicio, fin))
        horarios.sort(key=lambda h: h[1])
        secuencia = [(a["id_actividad"], orden, a_texto(i), a_texto(f)) for orden, (a, i, f) in enumerate(horarios, start=1)]
        distancia, tiempo, anterior = 0, 0, None
        for a, _, _ in horarios:
            if anterior is not None:
                traslado = self.traslado(anterior, a)
                distancia += traslado["km"]
                tiempo += traslado["minutos"]
            anterior = a

        titulo = f"Nueva votación en {itinerario['nombre_grupo']}"[:100]
        aviso = (f"Propusieron {poi['nombre']} el {fecha.strftime('%d/%m')} a las {a_texto(inicio)}. "
                 f"Votá antes del {cierre.strftime('%d/%m %H:%M')}")
        avisos = [(u, titulo, aviso, ahora) for u in self.itinerario_dao.get_integrantes(itinerario["id_grupo"]) if u != id_usuario]
        descripcion = (comentario or "").strip() or poi["descripcion"] or poi["nombre"]
        notificados = self.propuesta_dao.registrar(
            id_itinerario, fecha, secuencia, round(distancia, 2), tiempo, (descripcion[:200], id_poi), cierre, avisos,
        )
        if notificados is None:
            raise ErrorCasoDeUso("2.a", "El lugar ya forma parte del día")
        actualizado = next(d for d in self.itinerario_dao.get_dias(id_itinerario) if d["fecha"] == fecha)
        return {
            "mensaje": "Propuesta enviada al grupo",
            "notificados": notificados,
            "fecha_cierre_votacion": cierre,
            "dia": self.detalle_dia(actualizado),
        }

    def preparar_propuesta(self, id_usuario, id_itinerario, fecha):
        itinerario = self.itinerario_visible(id_usuario, id_itinerario)
        if itinerario["id_grupo"] is None:
            raise ErrorCasoDeUso("precondicion", "Solo se pueden proponer actividades en viajes grupales")
        if itinerario["estado"] != "Confirmado":
            raise ErrorCasoDeUso("precondicion", "El itinerario todavía no está confirmado")
        if itinerario["fecha_fin"] < date.today():
            raise ErrorCasoDeUso("precondicion", "El viaje ya finalizó")
        for dia in self.itinerario_dao.get_dias(id_itinerario):
            if dia["fecha"] == fecha:
                return itinerario, dia
        raise ErrorCasoDeUso("dia", "El día no pertenece al itinerario")

    def lugares_del_dia(self, id_itinerario, fecha, texto):
        itinerario = self.itinerario_dao.get_itinerario(id_itinerario)
        dia_semana = DIAS_SEMANA[fecha.weekday()]
        resultado = []
        for l in self.itinerario_dao.get_lugares(itinerario["id_ciudad"], fecha, id_itinerario, texto.strip()):
            horario = self.itinerario_dao.get_horarios(l["id_poi"])
            if not horario:
                abierto = None
            elif dia_semana in horario:
                abre, cierra = a_minutos(horario[dia_semana][0]), a_minutos(horario[dia_semana][1])
                abierto = f"Abre de {a_texto(abre)} a {a_texto(cierra)}"
            else:
                abierto = f"Cerrado los {dia_semana.lower()}"
            resultado.append({
                "id_poi": l["id_poi"],
                "nombre": l["nombre"],
                "categoria": l["nombre_categoria"],
                "direccion": l["direccion_fisica"],
                "duracion": l["tiempo_prom_estimado"] or DURACION_SIN_DATO,
                "horario": abierto,
            })
        return resultado