import uuid
from datetime import date, timedelta

import requests

from app.dominio.itinerario import Itinerario
from app.persistencia.usuario_dao import UsuarioDao
from app.persistencia.itinerario_dao import ItinerarioDao
from app.persistencia.poi_dao import PoiDao
from app.persistencia.ciudad_dao import CiudadDao
from app.persistencia.traslado_dao import TrasladoDao
from app.servicios_externos.api_lugares import ApiLugares
from app.servicios_externos.api_popularidad import ApiPopularidad
from app.servicios_externos.api_mapas import ApiMapas
from app.servicios_externos.api_guia_viaje import ApiGuiaViaje
from app.servicios_externos.motor_ia import MotorIA, ErrorMotorIA
from app.utilidades import distancia_m, estimar_traslado_a_pie

MAX_CANDIDATOS = 30        
DIAS_VALIDEZ_TRASLADOS = 7   
MINIMO_DE_LA_GUIA = 6     


class ErrorCasoDeUso(Exception):
    def __init__(self, codigo, mensaje, opciones=None):
        super().__init__(mensaje)
        self.codigo = codigo
        self.mensaje = mensaje
        self.opciones = opciones


class ControladorItinerario:

    def __init__(self):
        self.usuario_dao = UsuarioDao()
        self.poi_dao = PoiDao()
        self.ciudad_dao = CiudadDao()
        self.traslado_dao = TrasladoDao()
        self.itinerario_dao = ItinerarioDao()
        self.api_lugares = ApiLugares()
        self.api_popularidad = ApiPopularidad()
        self.api_mapas = ApiMapas()
        self.api_guia = ApiGuiaViaje()
        self.motor_ia = MotorIA()
        self.propuestas_pendientes = {}
        self.propuestas_grupales = {}  

    def generar_propuesta(self, id_usuario, id_ciudad, f_ini, f_fin, presupuesto):
 
        if not self.validar_fechas(f_ini, f_fin):
            raise ErrorCasoDeUso("1.b", "Fechas inconsistentes")

        u = self.usuario_dao.get_one(id_usuario)
        s = u.get_suscripcion_activa()
        premium = s is not None and s.es_premium()

        cant_dias = self.calcular_cant_dias(f_ini, f_fin)
        if not premium and cant_dias > 3:
            raise ErrorCasoDeUso("1.a", "El plan Básico permite itinerarios de hasta 3 días",
                                 ["Iniciar prueba gratuita", "Contratar Plan Premium"])

        self.actualizar_pois_si_vencidos(id_ciudad)

        pois = self.poi_dao.get_pois_por_preferencias(id_ciudad, id_usuario)
        if len(pois) < min(4 * cant_dias, MAX_CANDIDATOS):
            raise ErrorCasoDeUso("1.c", "No hay POIs suficientes para esta ciudad")

        candidatos = self.elegir_candidatos(pois)
        tiempos_estimados = False
        try:
            geo_datos = self.obtener_traslados(candidatos)
        except requests.RequestException:
            geo_datos = self.calcular_tiempos_cache(id_ciudad, candidatos)
            if geo_datos is None:
                raise ErrorCasoDeUso("2.a.2", "No se pudo conectar con el servicio de mapas "
                                              "y no hay datos guardados para esta ciudad")
            tiempos_estimados = True

        comida_tipica = self.traer_comida_tipica(id_ciudad)
        try:
            datos_opt = self.motor_ia.ejecutar_optimizacion(candidatos, geo_datos, presupuesto,
                                                            cant_dias, comida_tipica)
        except ErrorMotorIA as e:
            raise ErrorCasoDeUso("ia", f"No se pudo generar el itinerario: {e}")

        itinerario = Itinerario.create(f_ini, f_fin, presupuesto, "Pendiente", id_ciudad, id_usuario)
        for d in datos_opt:
            fecha = f_ini + timedelta(days=d["dia"] - 1)
            dia = itinerario.agregar_dia(fecha, d["dia"], d["distancia_km"], d["tiempo_traslado_min"])
            for a in d["actividades"]:
                descripcion = a["descripcion"] or a["poi"].descripcion or ""
                dia.agregar_actividad(descripcion, a["poi"], a["orden"], a["h_ini"], a["h_fin"])

        id_propuesta = uuid.uuid4().hex
        self.propuestas_pendientes[id_propuesta] = itinerario

        return {
            "id_propuesta": id_propuesta,
            "estado": itinerario.estado,
            "mensaje_error": "Falla de conexión: usando caché" if tiempos_estimados else None,
            "dias": [self.detalle_dia(dia, d) for dia, d in zip(itinerario.dias, datos_opt)],
        }

    def generar_propuesta_grupal(self, id_usuario, id_grupo, presupuesto):
        grupo = self.itinerario_dao.get_itinerario_de_grupo(id_grupo)
        if grupo is None:
            raise ErrorCasoDeUso("grupo", "El viaje grupal no existe")
        if grupo["id_usuario_creador"] != id_usuario:
            raise ErrorCasoDeUso("permiso", "Solo quien creó el viaje puede generar el itinerario (RN18)")
        if grupo["estado"] != "Pendiente" or grupo["cant_dias"] > 0:
            raise ErrorCasoDeUso("generado", "El viaje grupal ya tiene un itinerario")
        propuesta = self.generar_propuesta(id_usuario, grupo["id_ciudad"], grupo["fecha_inicio"],
                                           grupo["fecha_fin"], presupuesto)
        self.propuestas_grupales[propuesta["id_propuesta"]] = grupo["id_itinerario"]
        return propuesta

    def detalle_dia(self, dia, datos_dia):
        """detalle-dia: fecha + distancia_total_recorrida + tiempo_total_traslado + actividades."""
        return {
            "dia": dia.dia,
            "fecha": dia.fecha,
            "titulo": datos_dia["titulo"],
            "distancia_total_recorrida": dia.distancia_total_recorrida,
            "tiempo_total_traslado": dia.tiempo_total_traslado,
            "actividades": [
                {   
                    "orden": da.orden_secuencia,
                    "nombre": da.actividad.poi.nombre,
                    "hora_inicio_prevista": da.hora_inicio_prevista.strftime("%H:%M"),
                    "hora_fin_prevista": da.hora_fin_prevista.strftime("%H:%M"),
                    "descripcion": da.actividad.descripcion,
                    "traslado": a["traslado"],   
                }
                for da, a in zip(dia.actividades, datos_dia["actividades"])
            ],
        }

    def confirmar_itinerario(self, id_propuesta, id_usuario):
        itinerario = self.propuestas_pendientes.get(id_propuesta)
        if itinerario is None or itinerario.id_usuario_creador != id_usuario:
            raise ErrorCasoDeUso("propuesta", "La propuesta no existe o ya fue confirmada")
        itinerario.set_estado("Confirmado")
        id_grupal = self.propuestas_grupales.get(id_propuesta)
        if id_grupal is None:
            self.itinerario_dao.save(itinerario)
        elif not self.itinerario_dao.guardar_en_grupo(itinerario, id_grupal):
            del self.propuestas_pendientes[id_propuesta]
            del self.propuestas_grupales[id_propuesta]
            raise ErrorCasoDeUso("generado", "El viaje grupal ya tiene un itinerario")
        else:
            del self.propuestas_grupales[id_propuesta]
        del self.propuestas_pendientes[id_propuesta]
        return {"id_itinerario": itinerario.id_itinerario,
                "estado": itinerario.estado,
                "mensaje": "Itinerario confirmado"}

    def obtener_traslados(self, pois):
        ids = [p.id_poi for p in pois]
        pares = {(o, d) for o in ids for d in ids if o != d}
        guardados = self.traslado_dao.get_traslados(ids, max_dias=DIAS_VALIDEZ_TRASLADOS)
        if pares.issubset(guardados.keys()):
            return guardados
        traslados = self.api_mapas.obtener_matriz_traslados(pois)
        self.traslado_dao.guardar(traslados)
        return traslados

    def calcular_tiempos_cache(self, id_ciudad, pois):
        guardados = self.traslado_dao.get_traslados([p.id_poi for p in pois])
        if not guardados:
            return None
        for p in pois:
            for q in pois:
                if p.id_poi != q.id_poi and (p.id_poi, q.id_poi) not in guardados:
                    guardados[(p.id_poi, q.id_poi)] = estimar_traslado_a_pie(
                        p.latitud, p.longitud, q.latitud, q.longitud)
        return guardados

    def elegir_candidatos(self, pois):
        """Toma lugares de cada categoría por turnos, hasta MAX_CANDIDATOS."""
        por_categoria = {}
        for p in pois:                       
            por_categoria.setdefault(p.categoria, []).append(p)

        candidatos = []
        while len(candidatos) < MAX_CANDIDATOS and any(por_categoria.values()):
            for lista in por_categoria.values():
                if lista and len(candidatos) < MAX_CANDIDATOS:
                    candidatos.append(lista.pop(0))
        return candidatos

    def actualizar_pois_si_vencidos(self, id_ciudad):
        ciudad = self.ciudad_dao.get_one(id_ciudad)
        if ciudad is None:
            raise ErrorCasoDeUso("precondicion", "La ciudad no está entre los destinos habilitados")
        if not ciudad.pois_vencidos():
            return

        try:
            guia = self.traer_guia(ciudad)
        except requests.RequestException:
            guia = []         

        try:
            lugares = self.api_lugares.traer_lugares(ciudad.latitud_centro, ciudad.longitud_centro)
            self.api_popularidad.agregar_popularidad(lugares)
        except requests.RequestException:
            return

        lugares = self.quitar_repetidos(lugares, guia)
        lugares = self.quitar_cubiertas_por_guia(lugares, guia)
        self.poi_dao.guardar_pois(id_ciudad, lugares + guia)
        self.ciudad_dao.marcar_pois_actualizados(id_ciudad)

    def traer_guia(self, ciudad):
        """Lugares para comer y beber que recomienda Wikivoyage, ubicados en el mapa."""
        lugares = self.api_guia.traer_lugares(ciudad.nombre_ciudad,
                                              ciudad.latitud_centro, ciudad.longitud_centro)
        ubicados = []
        for l in lugares:
            if l["latitud"] is None and l["direccion"]:
                punto = self.api_mapas.geocodificar(l["direccion"], ciudad.nombre_ciudad,
                                                     ciudad.latitud_centro, ciudad.longitud_centro)
                if punto:
                    l["latitud"], l["longitud"] = punto
            if l["latitud"] is not None:
                ubicados.append(l)
        return ubicados

    def traer_comida_tipica(self, id_ciudad):
        """Texto de la guía sobre qué se come en la ciudad; vacío si Wikivoyage no responde."""
        ciudad = self.ciudad_dao.get_one(id_ciudad)
        try:
            return self.api_guia.traer_texto_comida(ciudad.nombre_ciudad,
                                                    ciudad.latitud_centro, ciudad.longitud_centro)
        except requests.RequestException:
            return ""

    def quitar_repetidos(self, lugares, guia):
        """Si un lugar ya está en la guía (mismo nombre, a menos de 200 m), queda el de la guía."""
        resultado = []
        for l in lugares:
            igual = None
            for g in guia:
                mismo_nombre = (g["nombre"].lower() in l["nombre"].lower()
                                or l["nombre"].lower() in g["nombre"].lower())
                if mismo_nombre and distancia_m(l["latitud"], l["longitud"],
                                                g["latitud"], g["longitud"]) < 200:
                    igual = g
                    break
            if igual is None:
                resultado.append(l)
            else:
                igual["popularidad"] = l.get("popularidad", 0) 
        return resultado

    def quitar_cubiertas_por_guia(self, lugares, guia):
        """Si la guía trae suficientes lugares de una categoría, se usan esos y no los de OpenTripMap."""
        cantidad = {}
        for g in guia:
            cantidad[g["categoria"]] = cantidad.get(g["categoria"], 0) + 1
        cubiertas = {c for c, n in cantidad.items() if n >= MINIMO_DE_LA_GUIA}
        return [l for l in lugares if l["categoria"] not in cubiertas]

    def validar_fechas(self, f_ini, f_fin):
        return f_ini >= date.today() and f_fin >= f_ini

    def calcular_cant_dias(self, f_ini, f_fin):
        return (f_fin - f_ini).days + 1