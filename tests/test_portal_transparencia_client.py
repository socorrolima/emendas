import responses

from etl.portal_transparencia_client import ClientePortalTransparencia, ErroApiPortalTransparencia

import pytest

URL_EMENDAS = "https://api.portaldatransparencia.gov.br/api-de-dados/emendas"


@responses.activate
def test_envia_header_de_autenticacao():
    responses.add(responses.GET, URL_EMENDAS, json=[], status=200)
    cliente = ClientePortalTransparencia(token="token-teste", requisicoes_por_minuto=6000)

    cliente.listar_emendas_pagina(pagina=1, ano=2025)

    assert responses.calls[0].request.headers["chave-api-dados"] == "token-teste"


@responses.activate
def test_iterar_emendas_pagina_ate_lista_vazia():
    responses.add(responses.GET, URL_EMENDAS, json=[{"codigoEmenda": "1"}], status=200)
    responses.add(responses.GET, URL_EMENDAS, json=[{"codigoEmenda": "2"}], status=200)
    responses.add(responses.GET, URL_EMENDAS, json=[], status=200)
    cliente = ClientePortalTransparencia(token="token-teste", requisicoes_por_minuto=6000)

    registros = list(cliente.iterar_emendas(ano=2025))

    assert [r["codigoEmenda"] for r in registros] == ["1", "2"]
    assert len(responses.calls) == 3


@responses.activate
def test_retry_em_429_depois_sucesso():
    responses.add(responses.GET, URL_EMENDAS, status=429)
    responses.add(responses.GET, URL_EMENDAS, json=[{"codigoEmenda": "1"}], status=200)
    cliente = ClientePortalTransparencia(token="token-teste", requisicoes_por_minuto=6000)

    resultado = cliente.listar_emendas_pagina(pagina=1, ano=2025)

    assert resultado == [{"codigoEmenda": "1"}]
    assert len(responses.calls) == 2


@responses.activate
def test_erro_4xx_nao_recuperavel_levanta_excecao():
    responses.add(responses.GET, URL_EMENDAS, status=401, body="token invalido")
    cliente = ClientePortalTransparencia(token="token-invalido", requisicoes_por_minuto=6000)

    with pytest.raises(ErroApiPortalTransparencia):
        cliente.listar_emendas_pagina(pagina=1, ano=2025)
