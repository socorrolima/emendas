"""Cliente para a API de Dados do Portal da Transparencia -- endpoint de emendas parlamentares.

Endpoint, parametros de query e header de autenticacao confirmados na documentacao
publica (https://api.portaldatransparencia.gov.br/swagger-ui/index.html). Os nomes
exatos dos campos da resposta NAO foram confirmados contra uma chamada real (schema
Swagger nao acessivel via fetch estatico) -- por isso `mapear_emenda` e defensiva
(usa .get(), aceita variantes de nome) e o registro bruto e sempre preservado. Rode
scripts/inspecionar_resposta.py com um token real antes do backfill para validar.
"""
import logging
import time
from typing import Iterator, Optional

import requests

logger = logging.getLogger(__name__)

URL_BASE = "https://api.portaldatransparencia.gov.br/api-de-dados"
MAX_TENTATIVAS = 5


class ErroApiPortalTransparencia(Exception):
    pass


class ClientePortalTransparencia:
    def __init__(self, token: str, requisicoes_por_minuto: int = 300):
        self._token = token
        self._intervalo_min_segundos = 60.0 / requisicoes_por_minuto
        self._ultima_requisicao = 0.0
        self._sessao = requests.Session()
        self._sessao.headers.update({"chave-api-dados": token})

    def _aguardar_limite_taxa(self):
        decorrido = time.monotonic() - self._ultima_requisicao
        espera = self._intervalo_min_segundos - decorrido
        if espera > 0:
            time.sleep(espera)
        self._ultima_requisicao = time.monotonic()

    def _get(self, path: str, params: dict) -> list:
        ultimo_erro: Optional[Exception] = None
        for tentativa in range(1, MAX_TENTATIVAS + 1):
            self._aguardar_limite_taxa()
            try:
                resposta = self._sessao.get(f"{URL_BASE}{path}", params=params, timeout=30)
            except requests.RequestException as erro:
                ultimo_erro = erro
                logger.warning("Falha de rede (tentativa %s/%s): %s", tentativa, MAX_TENTATIVAS, erro)
                time.sleep(2**tentativa)
                continue

            if resposta.status_code == 429:
                espera = 2**tentativa
                logger.warning("Rate limit (429). Aguardando %ss antes de tentar de novo.", espera)
                time.sleep(espera)
                continue

            if resposta.status_code >= 500:
                logger.warning(
                    "Erro %s do servidor (tentativa %s/%s), tentando de novo.",
                    resposta.status_code,
                    tentativa,
                    MAX_TENTATIVAS,
                )
                time.sleep(2**tentativa)
                continue

            if resposta.status_code != 200:
                raise ErroApiPortalTransparencia(
                    f"GET {path} retornou {resposta.status_code}: {resposta.text[:500]}"
                )

            return resposta.json()

        raise ErroApiPortalTransparencia(
            f"GET {path} falhou apos {MAX_TENTATIVAS} tentativas: {ultimo_erro}"
        )

    def listar_emendas_pagina(self, pagina: int, ano: Optional[int] = None, **filtros) -> list:
        params = {"pagina": pagina, **filtros}
        if ano is not None:
            params["ano"] = ano
        return self._get("/emendas", params)

    def iterar_emendas(self, ano: Optional[int] = None, **filtros) -> Iterator[dict]:
        """Pagina ate a API devolver uma lista vazia."""
        pagina = 1
        while True:
            registros = self.listar_emendas_pagina(pagina=pagina, ano=ano, **filtros)
            if not registros:
                return
            for registro in registros:
                yield registro
            pagina += 1
