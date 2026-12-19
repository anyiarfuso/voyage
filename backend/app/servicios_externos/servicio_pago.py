import uuid

from app import config


class ServicioPago:

    def cobrar(self, descripcion, importe):
        return {
            "id_transaccion_mp": f"SIMULADO-{uuid.uuid4().hex[:12]}",
            "estado_pago": config.PAGO_SIMULADO,
        }
    
    def reintegrar(self, id_transaccion_mp, importe):
        return {"id_transaccion_mp": id_transaccion_mp, "estado_pago": config.REINTEGRO_SIMULADO}