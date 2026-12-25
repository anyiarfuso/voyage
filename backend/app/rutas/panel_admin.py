from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Response

from app.controladores.controlador_panel_admin import ControladorPanelAdmin, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_administrador

router = APIRouter(prefix="/admin/panel", tags=["Panel del administrador"])
controlador = ControladorPanelAdmin()


def error(e):
    return HTTPException(status_code=422, detail={"codigo": e.codigo, "mensaje": e.mensaje})


@router.get("")
def ver_panel(periodo: str = "mes", desde: Optional[str] = None, hasta: Optional[str] = None,
              ses: Sesion = Depends(sesion_administrador)):
    try:
        return controlador.panel(periodo, desde, hasta)
    except ErrorCasoDeUso as e:
        raise error(e)


@router.get("/informe")
def descargar_informe(periodo: str = "mes", desde: Optional[str] = None, hasta: Optional[str] = None,
                      ses: Sesion = Depends(sesion_administrador)):
    try:
        contenido, nombre = controlador.informe(ses.id_usuario, periodo, desde, hasta)
    except ErrorCasoDeUso as e:
        raise error(e)
    return Response(content=contenido, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{nombre}"', "Cache-Control": "no-store"})



@router.get("/excel")
def descargar_excel(periodo: str = "mes", desde: Optional[str] = None, hasta: Optional[str] = None,
                    ses: Sesion = Depends(sesion_administrador)):
    try:
        contenido, nombre = controlador.excel(periodo, desde, hasta)
    except ErrorCasoDeUso as e:
        raise error(e)
    return Response(content=contenido, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": f'attachment; filename="{nombre}"', "Cache-Control": "no-store"})