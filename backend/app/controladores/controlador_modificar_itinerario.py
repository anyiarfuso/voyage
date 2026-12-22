from datetime import date, datetime

from app.persistencia.itinerario_dao import ItinerarioDao
from app.persistencia.traslado_dao import TrasladoDao
from app.utilidades import describir_traslado, estimar_traslado_a_pie

DIAS_SEMANA = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
PRIMER_HORARIO = 8 * 60
ULTIMO_MINUTO = 24 * 60 - 1
PASO_ALTERNATIVAS = 15
CANTIDAD_ALTERNATIVAS = 3
DURACION_SIN_DATO = 60


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None, detalle=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones
        self.detalle = detalle


def a_minutos(valor):
    if hasattr(valor, "total_seconds"):
        return int(valor.total_seconds() // 60)
    return valor.hour * 60 + valor.minute


def a_texto(minutos):
    return f"{minutos // 60:02d}:{minutos % 60:02d}"


class ControladorModificarItinerario:

    def __init__(self):
        self.itinerario_dao = ItinerarioDao()
        self.traslado_dao = TrasladoDao()

    def ver(self, id_usuario, id_itinerario):
        itinerario = self.itinerario_visible(id_usuario, id_itinerario)
        dias = self.itinerario_dao.get_dias(id_itinerario)
        return {
            "id_itinerario": itinerario["id_itinerario"],
            "estado": itinerario["estado"],
            "ciudad": itinerario["nombre_ciudad"],
            "fecha_inicio": itinerario["fecha_inicio"],
            "fecha_fin": itinerario["fecha_fin"],
            "presupuesto_maximo": itinerario["presupuesto_maximo"],
            "es_grupal": itinerario["id_grupo"] is not None,
            "nombre_grupo": itinerario["nombre_grupo"],
            "puede_modificar": self.motivo_no_modificable(itinerario, id_usuario) is None,
                        "puede_cancelar": itinerario["estado"] != "Cancelado" and itinerario["fecha_fin"] >= date.today(),
            "dias": [self.detalle_dia(d) for d in dias],
        }

    def mover(self, id_usuario, id_itinerario, id_actividad, hora_inicio):
        itinerario, dia, actividad = self.preparar(id_usuario, id_itinerario, id_actividad)
        horas, minutos = hora_inicio.split(":")
        inicio = int(horas) * 60 + int(minutos)
        duracion = a_minutos(actividad["hora_fin_prevista"]) - a_minutos(actividad["hora_inicio_prevista"])
        fin = inicio + duracion
        if fin > ULTIMO_MINUTO:
            raise ErrorCasoDeUso("hora", "La actividad tiene que terminar antes de la medianoche")

        otras = [a for a in dia["actividades"] if a["id_actividad"] != id_actividad]
        horario = self.itinerario_dao.get_horarios(actividad["id_poi"])
        dia_semana = DIAS_SEMANA[dia["fecha"].weekday()]
        conflicto = self.buscar_conflicto(inicio, fin, otras, actividad["nombre"], horario, dia_semana)
        if conflicto:
            mensaje, detalle = conflicto
            alternativas = self.alternativas(inicio, duracion, otras, actividad["nombre"], horario, dia_semana)
            raise ErrorCasoDeUso("3.a", mensaje, alternativas, detalle)

        horarios = [(a, a_minutos(a["hora_inicio_prevista"]), a_minutos(a["hora_fin_prevista"])) for a in otras]
        horarios.append((actividad, inicio, fin))
        aviso = f"{actividad['nombre']} pasó a las {a_texto(inicio)} del {dia['fecha'].strftime('%d/%m')}"
        return self.guardar(itinerario, dia, horarios, None, aviso, "Actividad movida")

    def lugares(self, id_usuario, id_itinerario, fecha, texto):
        itinerario, dia = self.preparar_dia(id_usuario, id_itinerario, fecha)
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

    def agregar(self, id_usuario, id_itinerario, fecha, id_poi, hora_inicio):
        itinerario, dia = self.preparar_dia(id_usuario, id_itinerario, fecha)
        poi = self.itinerario_dao.get_poi(id_poi)
        if poi is None or poi["id_ciudad"] != itinerario["id_ciudad"]:
            raise ErrorCasoDeUso("lugar", "El lugar no pertenece a la ciudad del viaje")
        if any(a["id_poi"] == id_poi for a in dia["actividades"]):
            raise ErrorCasoDeUso("lugar", "Ese lugar ya está en el día")
        horas, minutos = hora_inicio.split(":")
        inicio = int(horas) * 60 + int(minutos)
        duracion = poi["tiempo_prom_estimado"] or DURACION_SIN_DATO
        fin = inicio + duracion
        if fin > ULTIMO_MINUTO:
            raise ErrorCasoDeUso("hora", "La actividad tiene que terminar antes de la medianoche")

        horario = self.itinerario_dao.get_horarios(id_poi)
        dia_semana = DIAS_SEMANA[fecha.weekday()]
        conflicto = self.buscar_conflicto(inicio, fin, dia["actividades"], poi["nombre"], horario, dia_semana)
        if conflicto:
            mensaje, detalle = conflicto
            alternativas = self.alternativas(inicio, duracion, dia["actividades"], poi["nombre"], horario, dia_semana)
            raise ErrorCasoDeUso("3.a", mensaje, alternativas, detalle)

        nueva = {"id_actividad": None, "id_poi": id_poi, "latitud": poi["latitud"], "longitud": poi["longitud"]}
        horarios = [(a, a_minutos(a["hora_inicio_prevista"]), a_minutos(a["hora_fin_prevista"])) for a in dia["actividades"]]
        horarios.append((nueva, inicio, fin))
        aviso = f"Se agregó {poi['nombre']} el {fecha.strftime('%d/%m')} a las {a_texto(inicio)}"
        return self.guardar(itinerario, dia, horarios, None, aviso, "Actividad agregada",
                            (poi["descripcion"] or poi["nombre"], id_poi))

    def preparar_dia(self, id_usuario, id_itinerario, fecha):
        itinerario = self.itinerario_visible(id_usuario, id_itinerario)
        motivo = self.motivo_no_modificable(itinerario, id_usuario)
        if motivo:
            raise ErrorCasoDeUso("precondicion", motivo)
        for dia in self.itinerario_dao.get_dias(id_itinerario):
            if dia["fecha"] == fecha:
                return itinerario, dia
        raise ErrorCasoDeUso("dia", "El día no pertenece al itinerario")

    def eliminar(self, id_usuario, id_itinerario, id_actividad):
        itinerario, dia, actividad = self.preparar(id_usuario, id_itinerario, id_actividad)
        horarios = [(a, a_minutos(a["hora_inicio_prevista"]), a_minutos(a["hora_fin_prevista"]))
                    for a in dia["actividades"] if a["id_actividad"] != id_actividad]
        aviso = f"Se quitó {actividad['nombre']} del {dia['fecha'].strftime('%d/%m')}"
        return self.guardar(itinerario, dia, horarios, id_actividad, aviso, "Actividad eliminada")

    def preparar(self, id_usuario, id_itinerario, id_actividad):
        itinerario = self.itinerario_visible(id_usuario, id_itinerario)
        motivo = self.motivo_no_modificable(itinerario, id_usuario)
        if motivo:
            raise ErrorCasoDeUso("precondicion", motivo)
        for dia in self.itinerario_dao.get_dias(id_itinerario):
            for actividad in dia["actividades"]:
                if actividad["id_actividad"] == id_actividad:
                    if actividad["estado"] == "En votación":
                        raise ErrorCasoDeUso(
                            "2.a", "La actividad no puede modificarse hasta el cierre de la votación")
                    return itinerario, dia, actividad
        raise ErrorCasoDeUso("actividad", "La actividad no pertenece al itinerario")

    def guardar(self, itinerario, dia, horarios, id_eliminada, aviso, mensaje, nueva=None):
        horarios.sort(key=lambda h: h[1])
        secuencia = [(a["id_actividad"], orden, a_texto(inicio), a_texto(fin))
                     for orden, (a, inicio, fin) in enumerate(horarios, start=1)]
        distancia, tiempo = 0, 0
        anterior = None
        for a, _, _ in horarios:
            if anterior is not None:
                traslado = self.traslado(anterior, a)
                distancia += traslado["km"]
                tiempo += traslado["minutos"]
            anterior = a

        avisos = []
        if itinerario["id_grupo"] is not None:
            ahora = datetime.now()
            titulo = f"Cambios en {itinerario['nombre_grupo']}"[:100]
            for id_usuario in self.itinerario_dao.get_integrantes(itinerario["id_grupo"]):
                if id_usuario != itinerario["id_usuario_creador"]:
                    avisos.append((id_usuario, titulo, aviso, ahora))

        notificados = self.itinerario_dao.actualizar_dia(itinerario["id_itinerario"], dia["fecha"], secuencia,
                                                                                                                  id_eliminada, round(distancia, 2), tiempo, avisos, nueva)
        actualizado = next(d for d in self.itinerario_dao.get_dias(itinerario["id_itinerario"])
                           if d["fecha"] == dia["fecha"])
        return {"mensaje": mensaje, "notificados": notificados, "dia": self.detalle_dia(actualizado)}

    def itinerario_visible(self, id_usuario, id_itinerario):
        itinerario = self.itinerario_dao.get_itinerario(id_itinerario)
        if itinerario is None:
            raise ErrorCasoDeUso("itinerario", "El itinerario no existe")
        if itinerario["id_usuario_creador"] == id_usuario:
            return itinerario
        if itinerario["id_grupo"] is not None and id_usuario in self.itinerario_dao.get_integrantes(itinerario["id_grupo"]):
            return itinerario
        raise ErrorCasoDeUso("itinerario", "El itinerario no existe")

    def motivo_no_modificable(self, itinerario, id_usuario):
        if itinerario["estado"] != "Confirmado":
            return "El itinerario todavía no está confirmado"
        if itinerario["fecha_fin"] < date.today():
            return "El viaje ya finalizó y no puede modificarse"
        if itinerario["id_usuario_creador"] != id_usuario:
            return "Solo el creador del grupo puede modificar el itinerario"
        return None

    def buscar_conflicto(self, inicio, fin, otras, nombre, horario, dia_semana):
        for o in otras:
            o_inicio, o_fin = a_minutos(o["hora_inicio_prevista"]), a_minutos(o["hora_fin_prevista"])
            if inicio < o_fin and o_inicio < fin:
                return "Conflicto de horario con otra actividad", f"{o['nombre']} ({a_texto(o_inicio)} – {a_texto(o_fin)})"
        if horario:
            if dia_semana not in horario:
                return "Local cerrado en ese horario", f"{nombre} no abre los {dia_semana.lower()}"
            abre, cierra = a_minutos(horario[dia_semana][0]), a_minutos(horario[dia_semana][1]) or 24 * 60
            if inicio < abre or fin > cierra:
                return "Local cerrado en ese horario", f"{nombre} abre de {a_texto(abre)} a {a_texto(cierra % (24 * 60))}"
        return None

    def alternativas(self, inicio, duracion, otras, nombre, horario, dia_semana):
        libres = [m for m in range(PRIMER_HORARIO, ULTIMO_MINUTO - duracion + 1, PASO_ALTERNATIVAS)
                  if self.buscar_conflicto(m, m + duracion, otras, nombre, horario, dia_semana) is None]
        cercanas = sorted(libres, key=lambda m: abs(m - inicio))[:CANTIDAD_ALTERNATIVAS]
        return [a_texto(m) for m in sorted(cercanas)]

    def traslado(self, origen, destino):
        guardado = self.traslado_dao.get_traslados([origen["id_poi"], destino["id_poi"]])
        par = guardado.get((origen["id_poi"], destino["id_poi"]))
        if par is None:
            par = estimar_traslado_a_pie(float(origen["latitud"]), float(origen["longitud"]),
                                         float(destino["latitud"]), float(destino["longitud"]))
        return describir_traslado(*par)

    def detalle_dia(self, dia):
        actividades = []
        anterior = None
        for a in dia["actividades"]:
            actividades.append({
                "id_actividad": a["id_actividad"],
                "orden": a["orden_secuencia"],
                "nombre": a["nombre"],
                "categoria": a["nombre_categoria"],
                "hora_inicio_prevista": a_texto(a_minutos(a["hora_inicio_prevista"])),
                "hora_fin_prevista": a_texto(a_minutos(a["hora_fin_prevista"])),
                "descripcion": a["descripcion"],
                "estado": a["estado"],
                "traslado": self.traslado(anterior, a) if anterior is not None else None,
            })
            anterior = a
        return {
            "dia": dia["dia"],
            "fecha": dia["fecha"],
            "distancia_total_recorrida": float(dia["distancia_total_recorrida"]),
            "tiempo_total_traslado": dia["tiempo_total_traslado"],
            "actividades": actividades,
        }