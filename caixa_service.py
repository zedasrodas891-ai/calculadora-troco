import re
from dataclasses import dataclass
from decimal import Decimal

@dataclass(frozen=True)
class ResultadoTroco:
    status: str
    mensagem: str
    troco: Decimal | None = None
    faltante: Decimal | None = None

_FORMATO = re.compile(r"(\d{1,3}(\.\d{3})+|\d+)(,\d{1,2})?|\d+\.\d{1,2}")
_MILHAR = re.compile(r"\d{1,3}(\.\d{3})+")

def parse_moeda_br(texto: str) -> Decimal:
    limpo = texto.strip().removeprefix("R$").strip()
    if not _FORMATO.fullmatch(limpo):
        raise ValueError("Digite um valor como 1.234,56")
    if "," in limpo or _MILHAR.fullmatch(limpo):
        limpo= limpo.replace(".", "").replace(",",".")
    return Decimal(limpo)

def calcular_troco_venda(preco_texto: str, recebido_texto: str) -> ResultadoTroco:
    # 1. Converter ambos para Decimal (capturando ValueError)
    try:
        preco = parse_moeda_br(preco_texto)
        recebido = parse_moeda_br(recebido_texto)
    except ValueError as erro:
        return ResultadoTroco(status="erro", mensagem=str(erro))

    # 2. Validar preco <= 0 ou recebido < 0
    if preco <= 0:
        return ResultadoTroco(status="erro", mensagem="O preço deve ser maior que zero.")
    if recebido < 0:
        return ResultadoTroco(status="erro", mensagem="O valor recebido não pode ser negativo.")

    # 3. Se recebido < preco -> retornar status="insuficiente" com faltante
    if recebido < preco:
        return ResultadoTroco(
            status="insuficiente",
            mensagem="Valor insuficiente.",
            faltante=round(preco - recebido, 2),
        )

    # 4. Caso contrário -> retornar status="ok" com troco
    return ResultadoTroco(
        status="ok",
        mensagem="Troco calculado.",
        troco=round(recebido - preco, 2),
    )

_CEDULAS_EM_CENTAVOS = (20000, 10000, 5000, 2000, 1000, 500, 200, 100, 50, 25, 10, 5, 1)

def separar_troco(troco = Decimal) -> list[tuple[int, Decimal]]:
    resto = int(troco * 100)
    partes = []
    for centavos in _CEDULAS_EM_CENTAVOS:
        quantidade, resto = divmod(resto, centavos)
        if quantidade:
            partes.append((quantidade, Decimal(centavos) / 100))
    return partes
    
