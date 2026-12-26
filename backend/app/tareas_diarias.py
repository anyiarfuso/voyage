import asyncio
import logging
from datetime import datetime, timedelta
from app.controladores.controlador_avisos_automaticos import ControladorAvisosAutomaticos
from app.controladores.controlador_canjear_promocion import VALIDEZ_CODIGO
from app.controladores.controlador_sospechosas import ControladorSospechosas
from app.controladores.controlador_registrar_voto import ControladorRegistrarVoto
from app.controladores.controlador_calidad import ControladorCalidad
from app.controladores.controlador_servicios import ControladorServicios
from app.controladores.controlador_respaldos import ControladorRespaldos
from app.persistencia.tareas_dao import TareasDao


CADA_CUANTO = timedelta(hours=1)

registro = logging.getLogger("voyage.tareas")
votaciones = ControladorRegistrarVoto()
tareas_dao = TareasDao()
avisos = ControladorAvisosAutomaticos()
calidad = ControladorCalidad()
servicios = ControladorServicios()
respaldos = ControladorRespaldos()
sospechosas = ControladorSospechosas()

def ejecutar_tareas(ahora=None):
    ahora = ahora or datetime.now()
    resultado = {}
    resultado.update(votaciones.cerrar_vencidas(ahora))
    resultado.update(tareas_dao.actualizar_promociones(ahora.date()))
    resultado.update(tareas_dao.expirar_canjes(ahora - VALIDEZ_CODIGO))
    resultado.update(avisos.ejecutar(ahora))
    resultado.update(calidad.avisar(ahora))
    resultado.update(servicios.avisar(ahora))
    resultado.update(respaldos.automatico(ahora))
    resultado.update(sospechosas.avisar(ahora))
    return resultado


async def correr_tareas_diarias():
    while True:
        try:
            resultado = await asyncio.to_thread(ejecutar_tareas)
            registro.info("Tareas automáticas: %s", resultado)
        except Exception:
            registro.exception("Fallaron las tareas automáticas")
        await asyncio.sleep(CADA_CUANTO.total_seconds())