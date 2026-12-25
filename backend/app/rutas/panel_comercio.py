from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response

from app.controladores.controlador_panel_comercio import ControladorPanelComercio, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_comercio

router = APIRouter(prefix="/comercios", tags=["Panel del comercio"])
controlador = ControladorPanelComercio()

CODIGO_HTTP = {"comercio": 404, "aprobacion": 403, "promocion": 404, "fechas": 422}


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
    )


@router.get("/promociones/{id_promocion}/detalle")
def detalle_promocion(id_promocion: int, ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.detalle_promocion(ses.id_usuario, id_promocion)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.get("/buscar")
def buscar(texto: str = Query("", max_length=50), ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.buscar(ses.id_usuario, texto)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.get("/canjes/resumen")
def resumen_canjes(periodo: str = Query("Hoy", max_length=10), estado: str = Query("Todos", max_length=10),
                   pagina: int = Query(1, ge=1, le=10000), ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.canjes(ses.id_usuario, periodo, estado, pagina)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.get("/metricas")
def metricas(periodo: str = Query("90", max_length=5), desde: Optional[str] = Query(None, max_length=10),
             hasta: Optional[str] = Query(None, max_length=10), ses: Sesion = Depends(sesion_comercio)):
    try:
        return controlador.metricas(ses.id_usuario, periodo, desde, hasta)
    except ErrorCasoDeUso as e:
        raise error_http(e)

@router.get("/metricas/excel")
def excel_metricas(periodo: str = Query("90", max_length=5), desde: Optional[str] = Query(None, max_length=10),
                   hasta: Optional[str] = Query(None, max_length=10), ses: Sesion = Depends(sesion_comercio)):
    try:
        contenido, nombre = controlador.excel(ses.id_usuario, periodo, desde, hasta)
    except ErrorCasoDeUso as e:
        raise error_http(e)
    return Response(content=contenido, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": f'attachment; filename="{nombre}"', "Cache-Control": "no-store"})

@router.get("/metricas/informe")
def informe_metricas(periodo: str = Query("90", max_length=5), desde: Optional[str] = Query(None, max_length=10),
                     hasta: Optional[str] = Query(None, max_length=10), ses: Sesion = Depends(sesion_comercio)):
    try:
        contenido, nombre = controlador.informe(ses.id_usuario, periodo, desde, hasta)
    except ErrorCasoDeUso as e:
        raise error_http(e)
    return Response(content=contenido, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{nombre}"', "Cache-Control": "no-store"})