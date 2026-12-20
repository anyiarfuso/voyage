from fastapi import APIRouter, Depends, HTTPException

from app.controladores.controlador_unirse_viaje import ControladorUnirseViaje, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.unirse import CodigoInvitacion
from app.rutas.sesion import sesion_viajero

router = APIRouter(prefix="/viajes", tags=["Mis viajes"])
controlador = ControladorUnirseViaje()

CODIGO_HTTP = {"2.a": 404, "2.b": 410, "intentos": 429}


@router.get("")
def mis_viajes(ses: Sesion = Depends(sesion_viajero)):
    return controlador.mis_viajes(ses.id_usuario)


@router.post("/unirse")
def unirse(datos: CodigoInvitacion, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.unirse(ses.id_usuario, datos.codigo)
    except ErrorCasoDeUso as e:
        raise HTTPException(
            status_code=CODIGO_HTTP.get(e.codigo, 400),
            detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
        )