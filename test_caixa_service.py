from decimal import Decimal
import pytest
from caixa_service import calcular_troco_venda, parse_moeda_br, separar_troco

@pytest.mark.parametrize("texto, esperado", [
    ("10", "10"),
    ("10,5", "10.5"),
    ("10,50", "10.50"),
    ("1.234", "1234"),
    ("R$ 10", "10"),
    ("1.234,56", "1234.56")
])
def test_parse_moeda_br(texto, esperado):
    assert str(parse_moeda_br(texto)) == esperado

@pytest.mark.parametrize("texto", ["", "abc", "-1", "0,001", "1e30", "nan"])
def test_rejeita_valores_invalidos(texto):
    with pytest.raises(ValueError):
        parse_moeda_br(texto)

def test_calcula_troco():
    res = calcular_troco_venda("33,65","100")
    assert res.status == "ok"
    assert res.troco == Decimal("66.35")

def test_pagamento_exato():
    res = calcular_troco_venda("10", "10")
    assert res.status == "ok"
    assert res.troco == 0

def test_valor_insuficiente():
    res = calcular_troco_venda("10", "5")
    assert res.status == "insuficiente"
    assert res.faltante == Decimal("5")

@pytest.mark.parametrize("preco, recebido", [("0", "5"), ("abc", "5"), ("10", "")])
def test_entrada_com_erro(preco, recebido):
    assert calcular_troco_venda(preco, recebido).status == "erro"

def test_separa_notas_e_moedas():
    assert separar_troco(Decimal("66.35")) == [
        (1, Decimal("50")),
        (1, Decimal("10")),
        (1, Decimal("5")),
        (1, Decimal("1")),
        (1, Decimal("0.25")),
        (1, Decimal("0.10"))
    ]