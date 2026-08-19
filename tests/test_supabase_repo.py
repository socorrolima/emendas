from unittest.mock import MagicMock, patch

from etl.supabase_repo import RepositorioEmendas, TAMANHO_LOTE


@patch("etl.supabase_repo.create_client")
def test_substituir_ano_apaga_antes_de_inserir(create_client_mock):
    cliente_mock = MagicMock()
    create_client_mock.return_value = cliente_mock
    repo = RepositorioEmendas(url="https://x.supabase.co", service_key="chave")

    registros = [{"codigo_emenda": "1", "ano": 2025}]
    total = repo.substituir_ano(2025, registros)

    assert total == 1
    tabela_mock = cliente_mock.table.return_value
    tabela_mock.delete.return_value.eq.assert_called_once_with("ano", 2025)
    tabela_mock.insert.assert_called_once_with(registros)


@patch("etl.supabase_repo.create_client")
def test_substituir_ano_divide_insercao_em_lotes(create_client_mock):
    cliente_mock = MagicMock()
    create_client_mock.return_value = cliente_mock
    repo = RepositorioEmendas(url="https://x.supabase.co", service_key="chave")

    registros = [{"codigo_emenda": str(i), "ano": 2025} for i in range(TAMANHO_LOTE + 10)]
    total = repo.substituir_ano(2025, registros)

    assert total == TAMANHO_LOTE + 10
    tabela_mock = cliente_mock.table.return_value
    assert tabela_mock.insert.call_count == 2


@patch("etl.supabase_repo.create_client")
def test_substituir_ano_permite_codigo_emenda_repetido(create_client_mock):
    """codigoEmenda repete de verdade na API (REL. GERAL, S/I) -- substituir_ano
    nao pode depender de unicidade dessa coluna."""
    cliente_mock = MagicMock()
    create_client_mock.return_value = cliente_mock
    repo = RepositorioEmendas(url="https://x.supabase.co", service_key="chave")

    registros = [
        {"codigo_emenda": "REL. GERAL", "ano": 2016, "localidade_do_gasto": "A"},
        {"codigo_emenda": "REL. GERAL", "ano": 2016, "localidade_do_gasto": "B"},
    ]

    total = repo.substituir_ano(2016, registros)

    assert total == 2
