import json
from pathlib import Path

import pytest

from etl.mapeamento import mapear_emenda, _parse_valor

FIXTURE = Path(__file__).parent / "fixtures" / "emenda_exemplo.json"


def carregar_fixture():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_mapear_emenda_campos_basicos():
    resultado = mapear_emenda(carregar_fixture())

    assert resultado["codigo_emenda"] == "202512340001"
    assert resultado["ano"] == 2025
    assert resultado["nome_autor"] == "Fulano de Tal"
    assert resultado["funcao"] == "Saude"
    assert resultado["localidade_do_gasto"] == "BRASILIA - DF"


def test_mapear_emenda_converte_valor_formato_br():
    resultado = mapear_emenda(carregar_fixture())

    assert resultado["valor_empenhado"] == 1_500_000.00
    assert resultado["valor_pago"] == 1_000_000.00


def test_mapear_emenda_preserva_dados_brutos():
    bruto = carregar_fixture()
    resultado = mapear_emenda(bruto)

    assert resultado["dados_brutos"] == bruto


def test_mapear_emenda_sem_codigo_levanta_erro():
    bruto = carregar_fixture()
    del bruto["codigoEmenda"]

    with pytest.raises(ValueError):
        mapear_emenda(bruto)


@pytest.mark.parametrize(
    "entrada,esperado",
    [
        (None, None),
        ("", None),
        (1234.5, 1234.5),
        ("1234.5", 1234.5),
        ("1.234,56", 1234.56),
        ("nao e numero", None),
    ],
)
def test_parse_valor_casos_de_borda(entrada, esperado):
    assert _parse_valor(entrada) == esperado
