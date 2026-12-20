from tests.test_gastos import gasto, grupo_de_tres


def ultimo_gasto(bd):
    return bd("SELECT MAX(id_gasto) AS id FROM GASTOS")[0]["id"]


def test_detalle_con_lo_que_le_toca_a_cada_uno(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test"), json=gasto(ids))
    detalle = cliente.get(f"/grupos/{id_grupo}/gastos/{ultimo_gasto(bd)}", headers=entrar("ana@voyage.test")).json()
    assert detalle["pagador"] == "Pedro Premium"
    assert sorted(float(p["monto_asignado"]) for p in detalle["participantes"]) == [30000, 30000, 30000]
    assert detalle["puede_anular"] is False
    assert cliente.get(f"/grupos/{id_grupo}/gastos/{ultimo_gasto(bd)}", headers=entrar("pedro@voyage.test")).json()["puede_anular"] is True


def test_el_que_pago_anula_y_no_cuenta_mas(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test"), json=gasto(ids))
    id_gasto = ultimo_gasto(bd)
    cliente.get(f"/grupos/{id_grupo}/cuentas", headers=entrar("ana@voyage.test"))
    respuesta = cliente.post(f"/grupos/{id_grupo}/gastos/{id_gasto}/anular", headers=entrar("pedro@voyage.test"))
    assert respuesta.status_code == 200
    resumen = respuesta.json()
    assert (resumen["total_gastado"], resumen["saldo"]) == (0, 0)
    assert resumen["gastos"][0]["estado"] == "Anulado"
    fila = bd("SELECT estado, id_usuario_anulacion FROM GASTOS")[0]
    assert (fila["estado"], fila["id_usuario_anulacion"]) == ("Anulado", ids["pedro@voyage.test"])
    assert len(bd("SELECT * FROM GASTO_PARTICIPANTE")) == 3
    cuentas = cliente.get(f"/grupos/{id_grupo}/cuentas", headers=entrar("ana@voyage.test")).json()
    assert cuentas["a_mano"] is True
    assert cliente.post(f"/grupos/{id_grupo}/gastos/{id_gasto}/anular", headers=entrar("pedro@voyage.test")).status_code == 409


def test_el_creador_del_grupo_tambien_puede(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test"),
                 json=gasto(ids, id_pagador=ids["sofia@voyage.test"]))
    assert cliente.post(f"/grupos/{id_grupo}/gastos/{ultimo_gasto(bd)}/anular", headers=entrar("pedro@voyage.test")).status_code == 200


def test_otro_integrante_no_puede_anular(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test"), json=gasto(ids))
    respuesta = cliente.post(f"/grupos/{id_grupo}/gastos/{ultimo_gasto(bd)}/anular", headers=entrar("sofia@voyage.test"))
    assert respuesta.status_code == 403
    assert bd("SELECT estado FROM GASTOS")[0]["estado"] == "Activo"


def test_gasto_de_otro_grupo_o_inexistente(cliente, entrar, bd):
    id_grupo, ids = grupo_de_tres(cliente, entrar, bd)
    cliente.post(f"/grupos/{id_grupo}/gastos", headers=entrar("ana@voyage.test"), json=gasto(ids))
    assert cliente.get(f"/grupos/{id_grupo}/gastos/999", headers=entrar("ana@voyage.test")).status_code == 404
    assert cliente.post(f"/grupos/{id_grupo}/gastos/{ultimo_gasto(bd)}/anular", headers=entrar("victor@voyage.test")).status_code == 404