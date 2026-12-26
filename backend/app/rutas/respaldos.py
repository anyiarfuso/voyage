from fastapi import APIRouter, Depends, HTTPException

from app.controladores.controlador_respaldos import ControladorRespaldos, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_administrador

router = APIRouter(prefix="/admin/respaldos", tags=["Respaldos"])
controlador = ControladorRespaldos()


@router.get("")
def ver_respaldos(ses: Sesion = Depends(sesion_administrador)):
    return controlador.listar()


@router.post("")
def hacer_respaldo(ses: Sesion = Depends(sesion_administrador)):
    try:
        return controlador.crear(manual=True)
    except ErrorCasoDeUso as e:
        raise HTTPException(status_code=429, detail={"codigo": e.codigo, "mensaje": e.mensaje})