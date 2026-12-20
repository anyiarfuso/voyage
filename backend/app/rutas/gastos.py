from fastapi import APIRouter, Depends, HTTPException, Query

from app.controladores.controlador_registrar_gasto import ControladorRegistrarGasto, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.gasto import DatosGasto
from app.rutas.sesion import sesion_viajero

router = APIRouter(prefix="/grupos", tags=["Gastos"])
controlador = ControladorRegistrarGasto()

CODIGO_HTTP = {"grupo": 404, "gasto": 404, "permiso": 403, "anulado": 409}


def error_http(e):
    return HTTPException(
        status_code=CODIGO_HTTP.get(e.codigo, 400),
        detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
    )


@router.get("/{id_grupo}/gastos")
def resumen_gastos(id_grupo: int, filtro: str = Query("Todos", max_length=10), ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.resumen(ses.id_usuario, id_grupo, filtro)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.get("/{id_grupo}/gastos/formulario")
def formulario_gasto(id_grupo: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.formulario(ses.id_usuario, id_grupo)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/{id_grupo}/gastos")
def registrar_gasto(id_grupo: int, datos: DatosGasto, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.registrar(ses.id_usuario, id_grupo, datos)
    except ErrorCasoDeUso as e:
        raise error_http(e)



@router.get("/{id_grupo}/gastos/{id_gasto}")
def detalle_gasto(id_grupo: int, id_gasto: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.detalle(ses.id_usuario, id_grupo, id_gasto)
    except ErrorCasoDeUso as e:
        raise error_http(e)


@router.post("/{id_grupo}/gastos/{id_gasto}/anular")
def anular_gasto(id_grupo: int, id_gasto: int, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.anular(ses.id_usuario, id_grupo, id_gasto)
    except ErrorCasoDeUso as e:
        raise error_http(e)