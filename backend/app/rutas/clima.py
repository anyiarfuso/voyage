from fastapi import APIRouter, Depends, HTTPException

from app.controladores.controlador_clima_viaje import ControladorClimaViaje, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_viajero

router = APIRouter(prefix="/itinerarios", tags=["Clima del viaje"])
controlador = ControladorClimaViaje()

CODIGO_HTTP = {"itinerario": 404, "clima": 503}


@router.get("/{id_itinerario}/clima")
def clima_del_viaje(id_itinerario: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.clima(ses.id_usuario, id_itinerario)
    except ErrorCasoDeUso as e:
        raise HTTPException(status_code=CODIGO_HTTP.get(e.codigo, 400), detail={"codigo": e.codigo, "mensaje": e.mensaje})