from datetime import date, datetime, timedelta

from app.tareas_diarias import ejecutar_tareas
from tests.test_canjes import con_promocion, pedir_codigo
from tests.test_promociones import promo


def test_programada_pasa_a_activa_y_vencida_a_finalizada(cliente, entrar, bd):
    cabecera, activa = con_promocion(cliente, entrar, bd)
    programada = cliente.post("/comercios/promociones", headers=cabecera, json=promo(
        titulo_promo="Promo de enero", fecha_inicio=(date.today() + timedelta(days=2)).isoformat())).json()["id_promocion"]
    assert bd("SELECT estado FROM PROMOCIONES WHERE id_promocion = %s", (programada,))[0]["estado"] == "Programada"

    resultado = ejecutar_tareas(datetime.now() + timedelta(days=2))
    assert resultado["promociones_activadas"] == 1
    assert bd("SELECT estado FROM PROMOCIONES WHERE id_promocion = %s", (programada,))[0]["estado"] == "Activa"

    fin = bd("SELECT fecha_fin FROM PROMOCIONES WHERE id_promocion = %s", (activa,))[0]["fecha_fin"]
    resultado = ejecutar_tareas(datetime.combine(fin + timedelta(days=1), datetime.min.time()))
    assert resultado["promociones_finalizadas"] >= 1
    assert bd("SELECT estado FROM PROMOCIONES WHERE id_promocion = %s", (activa,))[0]["estado"] == "Finalizada"


def test_no_toca_pausadas_ni_dadas_de_baja(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    bd("UPDATE PROMOCIONES SET estado = 'Pausada'")
    ejecutar_tareas(datetime.now() + timedelta(days=400))
    assert bd("SELECT estado FROM PROMOCIONES")[0]["estado"] == "Pausada"


def test_expira_codigos_de_mas_de_24_horas(cliente, entrar, bd):
    _, id_promocion = con_promocion(cliente, entrar, bd)
    pedir_codigo(cliente, entrar("ana@voyage.test"), id_promocion)
    assert ejecutar_tareas()["canjes_expirados"] == 0
    assert ejecutar_tareas(datetime.now() + timedelta(hours=25))["canjes_expirados"] == 1
    assert bd("SELECT estado_canje FROM CANJES")[0]["estado_canje"] == "Expirado"
    assert len(bd("SELECT * FROM CANJES")) == 1


def test_correr_dos_veces_no_cambia_nada(cliente, entrar, bd):
    con_promocion(cliente, entrar, bd)
    ejecutar_tareas()
    assert ejecutar_tareas() == {"promociones_activadas": 0, "promociones_finalizadas": 0, "canjes_expirados": 0}