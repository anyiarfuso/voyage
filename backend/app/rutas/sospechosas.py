from fastapi import APIRouter, Depends, HTTPException, Query

from app.controladores.controlador_sospechosas import ControladorSospechosas, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_administrador

router = APIRouter(prefix="/admin/sospechosas", tags=["Actividad sospechosa"])
controlador = ControladorSospechosas()


@router.get("")
def ver_actividad_sospechosa(periodo: str = Query("24h", max_length=4), ses: Sesion = Depends(sesion_administrador)):
    try:
        return controlador.revisar(periodo)
    except ErrorCasoDeUso as e:
        raise HTTPException(status_code=422, detail={"codigo": e.codigo, "mensaje": e.mensaje})