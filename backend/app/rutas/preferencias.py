from fastapi import APIRouter, Depends, HTTPException

from app.controladores.controlador_registrar_preferencias import ControladorRegistrarPreferencias, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.esquemas.preferencias import IngresoPreferencias
from app.rutas.sesion import sesion_viajero

router = APIRouter(prefix="/preferencias", tags=["Preferencias"])
controlador = ControladorRegistrarPreferencias()


@router.get("")
def obtener_preferencias(ses: Sesion = Depends(sesion_viajero)):
    return controlador.obtener_preferencias(ses.id_usuario)


@router.post("")
def registrar_preferencias(datos: IngresoPreferencias, ses: Sesion = Depends(sesion_viajero)):
    try:
        return controlador.registrar_preferencias(
            ses.id_usuario,
            [(s.id_categoria, s.nivel_importancia) for s in datos.seleccion_intereses],
            datos.presupuesto_diario,
            datos.ritmo_viaje,
            datos.edad,
        )
    except ErrorCasoDeUso as e:
        raise HTTPException(
            status_code=400,
            detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
        )