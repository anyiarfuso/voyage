class Dia_Act:
    """DIA_ACT: una actividad dentro de un día, con su orden y su horario."""

    def __init__(self, actividad, orden_secuencia, hora_inicio_prevista, hora_fin_prevista):
        self.actividad = actividad
        self.orden_secuencia = orden_secuencia
        self.hora_inicio_prevista = hora_inicio_prevista
        self.hora_fin_prevista = hora_fin_prevista