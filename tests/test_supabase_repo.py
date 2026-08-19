from unittest.mock import MagicMock, patch

from etl.supabase_repo import RepositorioEmendas, TAMANHO_LOTE


@patch("etl.supabase_repo.create_client")
def test_upsert_lote_unico_pequeno(create_client_mock):
    cliente_mock = MagicMock()
    create_client_mock.return_value = cliente_mock
    repo = RepositorioEmendas(url="https://x.supabase.co", service_key="chave")

    registros = [{"codigo_emenda": "1", "ano": 2025}]
    total = repo.upsert_lote(registros)

    assert total == 1
    cliente_mock.table.assert_called_with("emendas")
    tabela_mock = cliente_mock.table.return_value
    tabela_mock.upsert.assert_called_once_with(registros, on_conflict="codigo_emenda,ano")


@patch("etl.supabase_repo.create_client")
def test_upsert_lote_divide_em_paginas(create_client_mock):
    cliente_mock = MagicMock()
    create_client_mock.return_value = cliente_mock
    repo = RepositorioEmendas(url="https://x.supabase.co", service_key="chave")

    registros = [{"codigo_emenda": str(i), "ano": 2025} for i in range(TAMANHO_LOTE + 10)]
    total = repo.upsert_lote(registros)

    assert total == TAMANHO_LOTE + 10
    tabela_mock = cliente_mock.table.return_value
    assert tabela_mock.upsert.call_count == 2
