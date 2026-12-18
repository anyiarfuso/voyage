from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.rutas import ciudades, itinerarios,preferencias,recuperacion, cuenta ,registro , sesion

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

@app.get("/hola")
def hola():
    return {"mensaje": "Hola, soy el servidor de Voyage"}