from fastapi import APIRouter, Depends, HTTPException

from app.controladores.controlador_notificaciones import ControladorNotificaciones, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.notificaciones import CambioConfiguracion
from app.rutas.sesion import sesion_actual

router = APIRouter(prefix="/notificaciones", tags=["Notificaciones"])
controlador = ControladorNotificaciones()

CODIGO_HTTP = {"tipo": 404, "RN28": 400}


@router.get("/configuracion")
def obtener_configuracion(ses: Sesion = Depends(sesion_actual)):
    return controlador.obtener_configuracion(ses.id_usuario, ses.rol)


@router.put("/configuracion/{id_tipo}")
def cambiar_configuracion(id_tipo: int, cambio: CambioConfiguracion, ses: Sesion = Depends(sesion_actual)):
    try:
        return controlador.cambiar_configuracion(ses.id_usuario, ses.rol, id_tipo, cambio.activa)
    except ErrorCasoDeUso as e:
        raise HTTPException(
            status_code=CODIGO_HTTP.get(e.codigo, 400),
            detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
        )