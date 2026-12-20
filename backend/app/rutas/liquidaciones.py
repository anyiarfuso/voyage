from fastapi import APIRouter, Depends, HTTPException

from app.controladores.controlador_saldar_deuda import ControladorSaldarDeuda, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_viajero

router = APIRouter(prefix="/grupos", tags=["Cuentas"])
controlador = ControladorSaldarDeuda()

CODIGO_HTTP = {"grupo": 404, "liquidacion": 404, "acreedor": 403, "pagado": 409}


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
    )


@router.get("/{id_grupo}/cuentas")
def cuentas_del_viaje(id_grupo: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.cuentas(ses.id_usuario, id_grupo)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/{id_grupo}/cuentas/{id_liquidacion}/pagado")
def marcar_pago(id_grupo: int, id_liquidacion: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.marcar_pago(ses.id_usuario, id_grupo, id_liquidacion)
    except ErrorCasoDeUso as e:
        raise error_http(e)