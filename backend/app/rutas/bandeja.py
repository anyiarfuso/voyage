from fastapi import APIRouter, Depends, HTTPException, Query

from app.controladores.controlador_bandeja import ControladorBandeja, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_actual

router = APIRouter(prefix="/notificaciones", tags=["Bandeja de notificaciones"])
controlador = ControladorBandeja()


def error_http(e):
    return HTTPException(status_code=404, detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones})


@router.get("")
def listar(pagina: int = Query(1, ge=1, le=10000), ses: Sesion = Depends(sesion_actual)):
    return controlador.listar(ses.id_usuario, pagina)


@router.get("/no-leidas")
def no_leidas(ses: Sesion = Depends(sesion_actual)):
    return controlador.no_leidas(ses.id_usuario)


@router.post("/leidas")
def marcar_todas(ses: Sesion = Depends(sesion_actual)):
    return controlador.marcar_todas(ses.id_usuario)


@router.post("/{id_notificacion}/leida")
def marcar_leida(id_notificacion: int, ses: Sesion = Depends(sesion_actual)):
    try:
        return controlador.marcar_leida(ses.id_usuario, id_notificacion)
    except ErrorCasoDeUso as e:
        raise error_http(e)