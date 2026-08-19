"""Traduz o JSON bruto da API para as colunas tipadas da tabela `emendas`.

Mantido separado do cliente HTTP porque essa e a parte que mais provavelmente
precisa de ajuste assim que confirmarmos os nomes reais dos campos com
scripts/inspecionar_resposta.py.
"""
from typing import Optional


def _primeiro_valor(bruto: dict, *chaves: str):
    for chave in chaves:
        if chave in bruto and bruto[chave] not in (None, ""):
            return bruto[chave]
    return None


def _parse_valor(valor) -> Optional[float]:
    """Aceita numero, None, ou string em formato BR (1.234,56) ou US (1234.56)."""
    if valor is None:
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    texto = str(valor).strip()
    if not texto:
        return None
    if "," in texto:
        texto = texto.replace(".", "").replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        return None


def mapear_emenda(bruto: dict) -> dict:
    codigo = _primeiro_valor(bruto, "codigoEmenda", "codigo")
    ano = _primeiro_valor(bruto, "ano", "anoEmenda")
    if codigo is None or ano is None:
        raise ValueError(f"Registro sem codigoEmenda/ano, nao da pra fazer upsert: {bruto}")

    return {
        "codigo_emenda": str(codigo),
        "numero_emenda": _primeiro_valor(bruto, "numeroEmenda", "numero"),
        "ano": int(ano),
        "nome_autor": _primeiro_valor(bruto, "nomeAutor", "autor"),
        "tipo_emenda": _primeiro_valor(bruto, "tipoEmenda", "tipo"),
        "localidade_do_gasto": _primeiro_valor(bruto, "localidadeDoGasto"),
        "funcao": _primeiro_valor(bruto, "funcao", "nomeFuncao"),
        "subfuncao": _primeiro_valor(bruto, "subfuncao", "nomeSubfuncao"),
        "valor_empenhado": _parse_valor(_primeiro_valor(bruto, "valorEmpenhado")),
        "valor_liquidado": _parse_valor(_primeiro_valor(bruto, "valorLiquidado")),
        "valor_pago": _parse_valor(_primeiro_valor(bruto, "valorPago")),
        "valor_resto_inscrito": _parse_valor(_primeiro_valor(bruto, "valorRestoInscrito")),
        "valor_resto_cancelado": _parse_valor(_primeiro_valor(bruto, "valorRestoCancelado")),
        "valor_resto_pago": _parse_valor(_primeiro_valor(bruto, "valorRestoPago")),
        "dados_brutos": bruto,
    }
