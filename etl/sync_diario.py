"""Sincronizacao incremental diaria: reimporta so o ano corrente (upsert idempotente).

Uso: python -m etl.sync_diario
Chamado pelo GitHub Actions (.github/workflows/sync_diario.yml).
"""
import datetime
import logging
import sys

from etl.config import Config
from etl.mapeamento import mapear_emenda
from etl.portal_transparencia_client import ClientePortalTransparencia, ErroApiPortalTransparencia
from etl.supabase_repo import RepositorioEmendas

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def rodar_sync_diario() -> bool:
    config = Config()
    cliente = ClientePortalTransparencia(
        token=config.portal_transparencia_token,
        requisicoes_por_minuto=config.requisicoes_por_minuto,
    )
    repositorio = RepositorioEmendas(config.supabase_url, config.supabase_service_key)

    ano_atual = datetime.date.today().year
    try:
        brutos = list(cliente.iterar_emendas(ano=ano_atual))
        registros = [mapear_emenda(bruto) for bruto in brutos]
        repositorio.upsert_lote(registros)
        logger.info("Sync diario: %s emendas de %s atualizadas", len(registros), ano_atual)
        return True
    except (ErroApiPortalTransparencia, ValueError) as erro:
        logger.error("Falha no sync diario: %s", erro)
        return False


if __name__ == "__main__":
    sucesso = rodar_sync_diario()
    sys.exit(0 if sucesso else 1)
