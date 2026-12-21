from fastapi import APIRouter, Depends, HTTPException

from app.controladores.controlador_itinerario import ControladorItinerario, ErrorCasoDeUso
from app.esquemas.itinerario import SolicitudItinerario, SolicitudItinerarioGrupal
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_viajero

router = APIRouter(prefix="/itinerarios", tags=["Itinerarios"])
controlador = ControladorItinerario()


@router.post("/propuesta")
def generar_propuesta(solicitud: SolicitudItinerario, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.generar_propuesta(
            ses.id_usuario,
            solicitud.id_ciudad,
            solicitud.fecha_inicio,
            solicitud.fecha_fin,
            solicitud.presupuesto_maximo,
        )
    except ErrorCasoDeUso as e:
        raise HTTPException(status_code=422,
                            detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones})

@router.post("/propuesta-grupal/{id_grupo}")
def generar_propuesta_grupal(id_grupo: int, solicitud: SolicitudItinerarioGrupal, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.generar_propuesta_grupal(ses.id_usuario, id_grupo, solicitud.presupuesto_maximo)
    except ErrorCasoDeUso as e:
        raise HTTPException(status_code={"grupo": 404, "permiso": 403, "generado": 409}.get(e.codigo, 422),
                            detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones})

@router.post("/propuesta/{id_propuesta}/confirmar")
def confirmar_propuesta(id_propuesta: str, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.confirmar_itinerario(id_propuesta, ses.id_usuario)
    except ErrorCasoDeUso as e:
        raise HTTPException(status_code=404,
                            detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones})