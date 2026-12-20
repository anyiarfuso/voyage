from fastapi import APIRouter, Depends, HTTPException, Path

from app.controladores.controlador_reportar_promocion import ControladorReportarPromocion, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.reporte import DatosReporte
from app.rutas.sesion import sesion_viajero

router = APIRouter(tags=["Reportes"])
controlador = ControladorReportarPromocion()

CODIGO_HTTP = {"promocion": 404, "1.a": 409}
CUIT = Path(pattern=r"^\d{2}-\d{8}-\d$")


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
    )


@router.get("/promociones/{cuit}/{id_promocion}/reporte")
def formulario_reporte(id_promocion: int, cuit: str = CUIT, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.formulario(ses.id_usuario, cuit, id_promocion)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/promociones/{cuit}/{id_promocion}/reporte")
def enviar_reporte(datos: DatosReporte, id_promocion: int, cuit: str = CUIT, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.enviar(ses.id_usuario, cuit, id_promocion, datos.motivo, datos.comentario)
    except ErrorCasoDeUso as e:
        raise error_http(e)