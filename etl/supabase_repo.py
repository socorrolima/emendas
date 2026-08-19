"""Grava a tabela `emendas` do Supabase, usando a service_role key.

A API do Portal da Transparencia nao garante uma chave natural estavel:
codigoEmenda se repete varias vezes por ano para emendas de relator-geral
("REL. GERAL") e para linhas sem identificacao ("S/I"), com combinacoes de
localidade/funcao/subfuncao tambem colidindo em alguns casos. Por isso, em
vez de upsert por chave, cada importacao SUBSTITUI o ano inteiro (apaga e
reinsere) -- e o padrao correto quando a fonte nao garante identidade de
linha estavel.
"""
import logging

from supabase import Client, create_client

logger = logging.getLogger(__name__)

TAMANHO_LOTE = 500


class RepositorioEmendas:
    def __init__(self, url: str, service_key: str):
        self._cliente: Client = create_client(url, service_key)

    def substituir_ano(self, ano: int, registros: list[dict]) -> int:
        """Apaga todas as linhas de `ano` e insere `registros` do zero.
        Retorna o total de registros inseridos."""
        self._cliente.table("emendas").delete().eq("ano", ano).execute()
        logger.info("Linhas antigas do ano %s removidas.", ano)

        total = 0
        for inicio in range(0, len(registros), TAMANHO_LOTE):
            lote = registros[inicio : inicio + TAMANHO_LOTE]
            self._cliente.table("emendas").insert(lote).execute()
            total += len(lote)
            logger.info("Inseridos %s registros do ano %s (total ate agora: %s)", len(lote), ano, total)
        return total
