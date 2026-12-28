import asyncio
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from fastapi.middleware.cors import CORSMiddleware
from app import auditoria, config, limite, monitoreo
from app.tareas_diarias import correr_tareas_diarias
from app.rutas import ciudades, comercios, solicitudes, itinerarios, canjes, preferencias, recuperacion, cuenta, notificaciones, soporte,registro, sesion, viajes_grupales, promociones, modificacion_itinerario, viajes, reportes, gastos, liquidaciones, propuestas, visibilidad_promociones, panel_comercio, bandeja, cupones, votos, compartir, exportar_pdf, clima, panel_admin, cancelar_viaje, mapa_admin, riesgo, calidad, servicios, respaldos, sospechosas, mis_datos, auditoria_admin, mantenimiento

@asynccontextmanager
async def ciclo_de_vida(app):
    tarea = asyncio.create_task(correr_tareas_diarias())
    yield
    tarea.cancel()

monitoreo.instalar()
app = FastAPI(title="Voyage", lifespan=ciclo_de_vida)

# Permite que la app abierta en el navegador de la compu (Expo web, puerto 8081) llame al backend
app.middleware("http")(limite.controlar)
app.middleware("http")(auditoria.registrar)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8081"],
    allow_methods=["*"],
    allow_headers=["*"], 
)
@app.middleware("http")
async def cabeceras_seguridad(request, call_next):
    respuesta = await call_next(request)
    respuesta.headers["X-Frame-Options"] = "DENY"
    respuesta.headers["X-Content-Type-Options"] = "nosniff"
    if not request.url.path.startswith(("/fotos", "/docs", "/openapi.json")):
        respuesta.headers["Cache-Control"] = "no-store"
    return respuesta

app.include_router(itinerarios.router)
app.include_router(ciudades.router)
app.include_router(promociones.router)
app.include_router(visibilidad_promociones.router)
app.include_router(modificacion_itinerario.router)
app.include_router(viajes.router)
app.include_router(sesion.router)
app.include_router(panel_comercio.router)
app.include_router(registro.router)
app.include_router(preferencias.router)
app.include_router(recuperacion.router)
app.include_router(cuenta.router)
app.include_router(notificaciones.router)
app.include_router(soporte.router)
app.include_router(comercios.router)
app.include_router(solicitudes.router)
app.include_router(viajes_grupales.router)
app.include_router(canjes.router)
app.include_router(reportes.router)
app.include_router(gastos.router)
app.include_router(liquidaciones.router)
app.include_router(propuestas.router)
app.include_router(bandeja.router)
app.include_router(cupones.router)
app.include_router(votos.router)
app.include_router(compartir.router)
app.include_router(exportar_pdf.router)
app.include_router(clima.router)
app.include_router(panel_admin.router)
app.include_router(cancelar_viaje.router)
app.include_router(mapa_admin.router)
app.include_router(riesgo.router)
app.include_router(calidad.router)
app.include_router(servicios.router)
app.include_router(respaldos.router)
app.include_router(sospechosas.router)
app.include_router(mis_datos.router)
app.include_router(auditoria_admin.router)
app.include_router(mantenimiento.router)

os.makedirs(config.CARPETA_FOTOS, exist_ok=True)
app.mount("/fotos", StaticFiles(directory=config.CARPETA_FOTOS), name="fotos")

@app.get("/hola")
def hola():
    return {"mensaje": "Hola, soy el servidor de Voyage"}