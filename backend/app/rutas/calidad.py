from fastapi import APIRouter, Depends

from app.controladores.controlador_calidad import ControladorCalidad
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_administrador

router = APIRouter(prefix="/admin/calidad", tags=["Calidad de datos"])
controlador = ControladorCalidad()


@router.get("")
def ver_calidad(ses: Sesion = Depends(sesion_administrador)):
    return controlador.revisar()