"""Roda ANTES do backfill: busca a pagina 1 de um ano real e imprime o JSON cru.

Uso: python -m scripts.inspecionar_resposta [ano]

Existe porque os nomes exatos dos campos devolvidos pela API nao foram
confirmados contra uma chamada real -- so a partir dos parametros e do header
de autenticacao documentados publicamente. Confira aqui se os nomes assumidos
em etl/mapeamento.py (codigoEmenda, nomeAutor, valorEmpenhado, etc.) batem com
a resposta real antes de confiar no backfill inteiro.
"""
import datetime
import json
import sys

from etl.config import Config
from etl.portal_transparencia_client import ClientePortalTransparencia


def main():
    ano = int(sys.argv[1]) if len(sys.argv) > 1 else datetime.date.today().year
    config = Config()
    cliente = ClientePortalTransparencia(
        token=config.portal_transparencia_token,
        requisicoes_por_minuto=config.requisicoes_por_minuto,
    )
    registros = cliente.listar_emendas_pagina(pagina=1, ano=ano)
    print(f"Ano {ano}, pagina 1: {len(registros)} registro(s)\n")
    if registros:
        print("Campos do primeiro registro:", sorted(registros[0].keys()))
        print()
        print(json.dumps(registros[0], indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
