import requests
from fastapi import APIRouter, HTTPException

from app.controladores.controlador_ciudad import ControladorCiudad
from app.esquemas.ciudad import CiudadElegida

router = APIRouter(prefix="/ciudades", tags=["Ciudades"])
controlador = ControladorCiudad()


@router.get("/buscar")
def buscar_ciudades(texto: str):
    try:
        return controlador.buscar(texto)
    except requests.RequestException:
        raise HTTPException(status_code=503,
                            detail={"codigo": "busqueda", "mensaje": "No se pudo buscar la ciudad", "opciones": None})


@router.post("")
def seleccionar_ciudad(ciudad: CiudadElegida):
    return controlador.seleccionar(ciudad.nombre_ciudad, ciudad.pais,
                                   ciudad.latitud, ciudad.longitud, ciudad.timezone)