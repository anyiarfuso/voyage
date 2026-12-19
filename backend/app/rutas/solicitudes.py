from typing import Optional

from fastapi import APIRouter, Depends, HTTPException

from app.controladores.controlador_revision_alta import ControladorRevisionAlta, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.revision import RechazoSolicitud
from app.rutas.sesion import sesion_administrador

router = APIRouter(prefix="/admin/solicitudes", tags=["Solicitudes de alta"])
controlador = ControladorRevisionAlta()

CODIGO_HTTP = {"solicitud": 404, "revisada": 409, "3.a.1.a": 400}


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
    )


@router.get("")
def listar_solicitudes(estado: Optional[str] = None, texto: Optional[str] = None, ses: Sesion = Depends(sesion_administrador)):
    return controlador.listar_solicitudes(estado, texto)


@router.get("/{cuit}")
def ver_solicitud(cuit: str, ses: Sesion = Depends(sesion_administrador)):
    try:
        return controlador.ver_solicitud(cuit)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/{cuit}/aprobar")
def aprobar_solicitud(cuit: str, ses: Sesion = Depends(sesion_administrador)):
    try:
        return controlador.aprobar(cuit, ses.id_usuario)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/{cuit}/rechazar")
def rechazar_solicitud(cuit: str, rechazo: RechazoSolicitud, ses: Sesion = Depends(sesion_administrador)):
    try:
        return controlador.rechazar(cuit, ses.id_usuario, rechazo.motivo)
    except ErrorCasoDeUso as e:
        raise error_http(e)