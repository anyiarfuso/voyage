from fastapi import APIRouter, Depends, HTTPException, Response

from app.controladores.controlador_exportar_pdf import ControladorExportarPdf, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_viajero

router = APIRouter(prefix="/itinerarios", tags=["Exportar PDF"])
controlador = ControladorExportarPdf()

CODIGO_HTTP = {"itinerario": 404, "1.a": 403, "precondicion": 409}


@router.get("/{id_itinerario}/pdf")
def exportar_pdf(id_itinerario: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        contenido, nombre = controlador.exportar(ses.id_usuario, id_itinerario)
    except ErrorCasoDeUso as e:
        raise HTTPException(status_code=CODIGO_HTTP.get(e.codigo, 400),
                            detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones})
    return Response(content=contenido, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{nombre}"', "Cache-Control": "no-store"})