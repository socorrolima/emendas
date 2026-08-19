"""Config lida de variaveis de ambiente. Nenhuma credencial hardcoded aqui."""
import os

from dotenv import load_dotenv

load_dotenv()


class ConfiguracaoAusente(Exception):
    pass


def _obrigatoria(nome: str) -> str:
    valor = os.environ.get(nome)
    if not valor:
        raise ConfiguracaoAusente(
            f"Variavel de ambiente {nome} nao definida. Confira o .env (veja .env.example)."
        )
    return valor


class Config:
    def __init__(self):
        self.portal_transparencia_token = _obrigatoria("PORTAL_TRANSPARENCIA_TOKEN")
        self.supabase_url = _obrigatoria("SUPABASE_URL")
        self.supabase_service_key = _obrigatoria("SUPABASE_SERVICE_KEY")
        self.ano_inicio = int(os.environ.get("ANO_INICIO", "2015"))
        self.requisicoes_por_minuto = int(os.environ.get("REQUISICOES_POR_MINUTO", "300"))
