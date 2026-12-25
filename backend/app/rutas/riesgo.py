from fastapi import APIRouter, Depends

from app.controladores.controlador_riesgo import ControladorRiesgo
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_administrador

router = APIRouter(prefix="/admin/riesgo", tags=["Suscriptores en riesgo"])
controlador = ControladorRiesgo()


@router.get("")
def ver_riesgo(ses: Sesion = Depends(sesion_administrador)):
    return controlador.riesgo()