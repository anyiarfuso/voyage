import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from fastapi.middleware.cors import CORSMiddleware
from app import config
from app.rutas import ciudades, itinerarios, preferencias, recuperacion, cuenta, notificaciones, soporte,registro , sesion

app = FastAPI(title="Voyage")

# Permite que la app abierta en el navegador de la compu (Expo web, puerto 8081) llame al backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8081"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(itinerarios.router)
app.include_router(ciudades.router)
app.include_router(sesion.router)
app.include_router(registro.router)
app.include_router(preferencias.router)
app.include_router(recuperacion.router)
app.include_router(cuenta.router)
app.include_router(notificaciones.router)
app.include_router(soporte.router)
os.makedirs(config.CARPETA_FOTOS, exist_ok=True)
app.mount("/fotos", StaticFiles(directory=config.CARPETA_FOTOS), name="fotos")

@app.get("/hola")
def hola():
    return {"mensaje": "Hola, soy el servidor de Voyage"}