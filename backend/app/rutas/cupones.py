from fastapi import APIRouter, Depends, Query

from app.controladores.controlador_cupones import ControladorCupones
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_viajero

router = APIRouter(prefix="/cupones", tags=["Mis cupones"])
controlador = ControladorCupones()


@router.get("")
def mis_cupones(pagina: int = Query(1, ge=1, le=10000), ses: Sesion = Depends(sesion_viajero)):
    return controlador.mis_cupones(ses.id_usuario, pagina)