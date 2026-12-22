from types import SimpleNamespace

import pytest

from app.servicios_externos.motor_ia import ErrorMotorIA, MotorIA

CATEGORIAS = ["Cultura", "Naturaleza", "Gastronomía", "Vida nocturna", "Cultura", "Gastronomía"]


def lugares(cantidad):
    return [SimpleNamespace(id_poi=i, nombre=f"Lugar {i}", categoria=CATEGORIAS[i % len(CATEGORIAS)],
                            popularidad_score=1, descripcion=f"Descripción {i}", tiempo_prom_estimado=None)
            for i in range(1, cantidad + 1)]


def distancias(pois):
    return {(p.id_poi, q.id_poi): (800, 600) for p in pois for q in pois if p.id_poi != q.id_poi}


def con_respuesta(monkeypatch, respuesta):
    monkeypatch.setattr(MotorIA, "_consultar_gemini", lambda self, prompt: respuesta)


def ids_de_dia(pois, desde, cantidad):
    return [p.id_poi for p in pois[desde:desde + cantidad]]


def test_reparto_de_un_viaje_corto_no_cambia():
    reparto = MotorIA()._reparto(lugares(30), 3)
    assert reparto["por_dia"] == 7
    assert reparto["manana"] + reparto["tarde"] + reparto["noche"] + (2 if reparto["comidas"] else 0) == 7


def test_reparto_de_un_viaje_largo_se_adapta_a_los_lugares():
    reparto = MotorIA()._reparto(lugares(30), 9)
    assert reparto["por_dia"] == 3
    assert reparto["comidas"] is False
    assert reparto["manana"] + reparto["tarde"] + reparto["noche"] == 3


def test_viaje_de_9_dias_sin_dias_vacios(monkeypatch):
    pois = lugares(30)
    dias = [{"dia": d + 1, "titulo": f"Día {d + 1}", "manana": ids_de_dia(pois, d * 4, 2),
             "tarde": ids_de_dia(pois, d * 4 + 2, 1), "noche": ids_de_dia(pois, d * 4 + 3, 1)} for d in range(7)]
    dias += [{"dia": 8, "titulo": "", "manana": [1, 2], "tarde": [3], "noche": [4]},
             {"dia": 9, "titulo": "", "manana": [], "tarde": [], "noche": []}]
    con_respuesta(monkeypatch, {"dias": dias})
    resultado = MotorIA().ejecutar_optimizacion(pois, distancias(pois), "Medio", 9)
    assert len(resultado) == 9
    assert all(d["actividades"] for d in resultado)
    assert resultado[8]["titulo"] == "Recorrido libre por la ciudad"


def test_si_la_ia_devuelve_menos_dias_se_completan(monkeypatch):
    pois = lugares(30)
    con_respuesta(monkeypatch, {"dias": [{"dia": 1, "titulo": "Centro", "manana": [1, 2], "tarde": [5], "noche": [4]}]})
    resultado = MotorIA().ejecutar_optimizacion(pois, distancias(pois), "Medio", 4)
    assert [d["dia"] for d in resultado] == [1, 2, 3, 4]
    assert all(d["actividades"] for d in resultado)


def test_ids_inventados_se_ignoran(monkeypatch):
    pois = lugares(12)
    con_respuesta(monkeypatch, {"dias": [{"dia": 1, "titulo": "Centro", "manana": [999, 1], "tarde": [5], "noche": [4]}]})
    resultado = MotorIA().ejecutar_optimizacion(pois, distancias(pois), "Medio", 1)
    assert [a["poi"].id_poi for a in resultado[0]["actividades"]] == [1, 5, 4]


def test_respuesta_sin_dias_sigue_siendo_error(monkeypatch):
    pois = lugares(10)
    con_respuesta(monkeypatch, {"dias": []})
    with pytest.raises(ErrorMotorIA):
        MotorIA().ejecutar_optimizacion(pois, distancias(pois), "Medio", 2)



class Corte(Exception):
    pass


@pytest.mark.parametrize("cantidad, alcanza", [(29, False), (30, True)])
def test_viaje_largo_alcanza_con_los_30_candidatos(bd, monkeypatch, cantidad, alcanza):
    from datetime import date, timedelta

    from app.controladores.controlador_itinerario import ControladorItinerario, ErrorCasoDeUso

    def cortar(self, pois):
        raise Corte()

    monkeypatch.setattr(ControladorItinerario, "actualizar_pois_si_vencidos", lambda self, id_ciudad: None)
    monkeypatch.setattr(ControladorItinerario, "elegir_candidatos", cortar)
    controlador = ControladorItinerario()
    monkeypatch.setattr(controlador.poi_dao, "get_pois_por_preferencias", lambda id_ciudad, id_usuario: lugares(cantidad))
    pedro = bd("SELECT id_usuario FROM USUARIOS WHERE mail = 'pedro@voyage.test'")[0]["id_usuario"]
    ciudad = bd("SELECT id_ciudad FROM CIUDADES LIMIT 1")[0]["id_ciudad"]
    inicio = date.today() + timedelta(days=5)
    esperado = Corte if alcanza else ErrorCasoDeUso
    with pytest.raises(esperado):
        controlador.generar_propuesta(pedro, ciudad, inicio, inicio + timedelta(days=15), "Medio")