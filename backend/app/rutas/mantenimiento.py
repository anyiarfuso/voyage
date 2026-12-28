from fastapi import APIRouter, Depends, HTTPException, Request

from app.auditoria import ip_de
from app.controladores.controlador_mantenimiento import ControladorMantenimiento, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.mantenimiento import AvisoMantenimiento
from app.rutas.sesion import sesion_administrador

router = APIRouter(tags=["Aviso de mantenimiento"])
controlador = ControladorMantenimiento()
CODIGO_HTTP = {"vigente": 409, "aviso": 404}


def error_http(e):
    return HTTPException(status_code=CODIGO_HTTP.get(e.codigo, 400), detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": None})


@router.get("/mantenimiento")
def ver_aviso():
    return controlador.aviso_publico()


@router.get("/admin/mantenimiento")
def ver_mantenimiento(ses: Sesion = Depends(sesion_administrador)):
    return controlador.estado()


@router.post("/admin/mantenimiento")
def publicar_aviso(datos: AvisoMantenimiento, request: Request, ses: Sesion = Depends(sesion_administrador)):
    try:
        return controlador.publicar(ses.id_usuario, datos.mensaje, datos.hasta, ip_de(request))
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/admin/mantenimiento/{id_aviso}/quitar")
def quitar_aviso(id_aviso: int, request: Request, ses: Sesion = Depends(sesion_administrador)):
    try:
        return controlador.quitar(ses.id_usuario, id_aviso, ip_de(request))
    except ErrorCasoDeUso as e:
        raise error_http(e)