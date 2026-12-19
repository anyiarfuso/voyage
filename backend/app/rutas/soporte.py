from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.controladores.controlador_soporte import ControladorSoporte, ErrorCasoDeUso
from app.dominio.sesion import Sesion
from app.rutas.sesion import sesion_viajero

router = APIRouter(prefix="/soporte", tags=["Soporte"])
controlador = ControladorSoporte()


@router.get("/formulario")
def obtener_formulario(ses: Sesion = Depends(sesion_viajero)):
    return controlador.obtener_formulario(ses.id_usuario)


@router.post("/consultas")
async def enviar_consulta(
    motivo: str = Form(""),
    mensaje: str = Form(""),
    adjunto: Optional[UploadFile] = File(None),
    ses: Sesion = Depends(sesion_viajero),
):
    tipo = adjunto.content_type if adjunto else None
    contenido = await adjunto.read(5 * 1024 * 1024 + 1) if adjunto else None
    try:
        return controlador.enviar_consulta(ses.id_usuario, motivo, mensaje[:2000], tipo, contenido)
    except ErrorCasoDeUso as e:
        raise HTTPException(
            status_code=400,
            detail={"codigo": e.codigo, "mensaje": e.mensaje, "opciones": e.opciones},
        )