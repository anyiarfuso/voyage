from fastapi import APIRouter, Depends

from app.controladores.controlador_servicios import ControladorServicios
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_administrador

router = APIRouter(prefix="/admin/servicios", tags=["Servicios externos"])
controlador = ControladorServicios()


@router.get("")
def ver_servicios(ses: Sesion = Depends(sesion_administrador)):
    return controlador.estado()