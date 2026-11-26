from fastapi import APIRouter, HTTPException

from app.controladores.controlador_itinerario import ControladorItinerario, ErrorCasoDeUso
from app.esquemas.itinerario import SolicitudItinerario

router = APIRouter(prefix="/itinerarios", tags=["Itinerarios"])
controlador = ControladorItinerario()


@router.post("/propuesta")
def generar_propuesta(solicitud: SolicitudItinerario):
    try:
        return controlador.generar_propuesta(
            solicitud.id_usuario,
            solicitud.id_ciudad,
            solicitud.fecha_inicio,
            solicitud.fecha_fin,
            solicitud.presupuesto_maximo,
        )
    except ErrorCasoDeUso as e:
        raise HTTPException(status_code=422,
                            detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones})


@router.post("/propuesta/{id_propuesta}/confirmar")
def confirmar_propuesta(id_propuesta: str):
    try:
        return controlador.confirmar_itinerario(id_propuesta)
    except ErrorCasoDeUso as e:
        raise HTTPException(status_code=404,
                            detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones})