"""Upsert incremental na tabela `emendas` do Supabase, usando a service_role key."""
import logging

from supabase import Client, create_client

logger = logging.getLogger(__name__)

TAMANHO_LOTE = 500


class RepositorioEmendas:
    def __init__(self, url: str, service_key: str):
        self._cliente: Client = create_client(url, service_key)

    def upsert_lote(self, registros: list[dict]) -> int:
        """Faz upsert em lotes de TAMANHO_LOTE, casando por (codigo_emenda, ano).
        Retorna o total de registros enviados."""
        total = 0
        for inicio in range(0, len(registros), TAMANHO_LOTE):
            lote = registros[inicio : inicio + TAMANHO_LOTE]
            (
                self._cliente.table("emendas")
                .upsert(lote, on_conflict="codigo_emenda,ano")
                .execute()
            )
            total += len(lote)
            logger.info("Upsert de %s registros (total ate agora: %s)", len(lote), total)
        return total
