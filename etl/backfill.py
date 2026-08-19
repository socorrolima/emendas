"""Carga historica unica: percorre ANO_INICIO ate o ano corrente, ano por ano.

Uso: python -m etl.backfill

Um erro numa pagina/ano especifico NAO derruba o backfill inteiro (uma carga
historica de varios anos e cara demais pra reiniciar do zero por causa de uma
pagina ruim) -- mas todo erro e logado com o contexto (ano) e o script termina
com exit code 1 se algo falhou, pra nunca sumir em silencio.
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


def rodar_backfill() -> bool:
    config = Config()
    cliente = ClientePortalTransparencia(
        token=config.portal_transparencia_token,
        requisicoes_por_minuto=config.requisicoes_por_minuto,
    )
    repositorio = RepositorioEmendas(config.supabase_url, config.supabase_service_key)

    ano_atual = datetime.date.today().year
    anos_com_erro = []

    for ano in range(config.ano_inicio, ano_atual + 1):
        logger.info("Importando emendas do ano %s", ano)
        try:
            brutos = list(cliente.iterar_emendas(ano=ano))
            registros = [mapear_emenda(bruto) for bruto in brutos]
            repositorio.upsert_lote(registros)
            logger.info("Ano %s: %s emendas importadas", ano, len(registros))
        except (ErroApiPortalTransparencia, ValueError) as erro:
            logger.error("Falha ao importar o ano %s: %s", ano, erro)
            anos_com_erro.append(ano)

    if anos_com_erro:
        logger.error("Backfill terminou com falhas nos anos: %s", anos_com_erro)
        return False

    logger.info("Backfill concluido sem erros.")
    return True


if __name__ == "__main__":
    sucesso = rodar_backfill()
    sys.exit(0 if sucesso else 1)
