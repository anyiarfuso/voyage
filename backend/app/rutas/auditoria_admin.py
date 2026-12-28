from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from app.controladores.controlador_auditoria import ControladorAuditoria, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_administrador

router = APIRouter(prefix="/admin/auditoria", tags=["Registro de auditoría"])
controlador = ControladorAuditoria()


@router.get("")
def ver_auditoria(periodo: str = Query("7d", max_length=4), categoria: Optional[str] = Query(None, max_length=20),
                  administrador: Optional[int] = Query(None, ge=1), pagina: int = Query(1, ge=1, le=10000),
                  ses: Sesion = Depends(sesion_administrador)):
    try:
        return controlador.listar(periodo, categoria, administrador, pagina)
    except ErrorCasoDeUso as e:
        raise HTTPException(status_code=400, detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": None})