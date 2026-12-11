from fastapi import APIRouter, Depends, Header, HTTPException

from app.controladores.controlador_iniciar_sesion import ControladorIniciarSesion, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.sesion import CredencialesAcceso

router = APIRouter(prefix="/sesion", tags=["Sesión"])
controlador = ControladorIniciarSesion()

CODIGO_HTTP = {"1.a": 401, "1.b": 403, "1.c": 403}


@router.post("")
def iniciar_sesion(credenciales: CredencialesAcceso):
    try:
        return controlador.iniciar_sesion(credenciales.mail, credenciales.contrasenia)
    except ErrorCasoDeUso as e:
        raise HTTPException(
            status_code=CODIGO_HTTP.get(e.codigo, 400),
            detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones, **e.datos},
        )



def sesion_actual(authorization: str = Header(default="")):
    token = authorization.removeprefix("Bearer ").strip()
    ses = Sesion.desde_token(token) if token else None
    if ses is None:
        raise HTTPException(
            status_code=401,
            detail={"codigo": "sesion", "mensaje": "Tu sesión venció. Volvé a iniciar sesión", "opciones": None},
        )
    return ses


def sesion_viajero(ses: Sesion = Depends(sesion_actual)):
    if ses.rol != "Viajero":
        raise HTTPException(
            status_code=403,
            detail={"codigo": "rol", "mensaje": "Esta función es solo para viajeros", "opciones": None},
        )
    return ses