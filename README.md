# Emendas Parlamentares

Pipeline que importa dados de emendas parlamentares da API de Dados do Portal
da Transparencia, guarda no Supabase, e publica um dashboard de leitura no
Vercel. Mesmo padrao do Agora BsB: GitHub Actions rodando o sync diario.

## Como funciona

- `etl/portal_transparencia_client.py` -- cliente HTTP para `GET
  /api-de-dados/emendas` (paginado, com rate limit e retry).
- `etl/mapeamento.py` -- traduz o JSON da API pras colunas da tabela. Guarda
  o registro bruto inteiro em `dados_brutos` (jsonb), entao nada se perde
  mesmo se algum campo estiver mapeado errado.
- `etl/backfill.py` -- carga historica unica, ano por ano, desde `ANO_INICIO`.
- `etl/sync_diario.py` -- reimporta so o ano corrente todo dia (upsert
  idempotente, por isso e seguro rodar todo dia sem duplicar).
- `frontend/` -- pagina estatica (HTML/JS puro) que le direto do Supabase
  com a chave `anon` (protegida por RLS de leitura) e publica no Vercel.

## Antes de tudo: os nomes dos campos da API nao estao 100% confirmados

Eu confirmei o endpoint (`GET /api-de-dados/emendas`), os parametros de
busca (`codigoEmenda`, `numeroEmenda`, `nomeAutor`, `tipoEmenda`, `ano`,
`codigoFuncao`, `codigoSubfuncao`, `pagina`) e o header de autenticacao
(`chave-api-dados`) na documentacao publica. O que eu **nao** consegui
confirmar foi o payload exato de resposta (o Swagger e renderizado via
JS e o schema completo nao veio no fetch).

Por isso, assim que voce tiver o token, rode isso antes de qualquer coisa:

```bash
python -m scripts.inspecionar_resposta 2025
```

Isso imprime o JSON cru do primeiro registro de 2025. Compare os nomes dos
campos com o que esta assumido em `etl/mapeamento.py` (`codigoEmenda`,
`nomeAutor`, `valorEmpenhado`, etc.) e ajuste ali se algo estiver diferente.

## Roteiro de setup

### 1. Token da API do Portal da Transparencia

1. Va em https://portaldatransparencia.gov.br/api-de-dados/cadastrar-email
2. Cadastre um e-mail (ou entre com Gov.br) -- o token chega por e-mail.
3. Guarde o token, ele vai virar `PORTAL_TRANSPARENCIA_TOKEN`.

### 2. Projeto Supabase

1. Crie um projeto em https://supabase.com/dashboard.
2. Em **SQL Editor**, rode o conteudo de
   `db/migrations/001_criar_tabela_emendas.sql`.
3. Em **Project Settings > API**, copie:
   - **Project URL** -> `SUPABASE_URL`
   - **service_role key** -> `SUPABASE_SERVICE_KEY` (fica so no backend/CI,
     nunca no frontend)
   - **anon public key** -> vai pro `frontend/config.js` (essa e publica por
     design, protegida pela policy de RLS que so permite `select`)

### 3. Configuracao local

```bash
cp .env.example .env
# preencha PORTAL_TRANSPARENCIA_TOKEN, SUPABASE_URL, SUPABASE_SERVICE_KEY no .env

python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt

python -m scripts.inspecionar_resposta 2025   # valida os campos, ver secao acima
pytest                                         # roda os testes
```

### 4. Backfill historico

Depois de validar o mapeamento, rode local (pode demorar, sao todos os anos
e municipios) ou dispare o workflow manual no GitHub:

```bash
python -m etl.backfill
```

`ANO_INICIO` no `.env` default e 2015 (emendas individualizadas existem
desde a EC 86/2015) -- ajuste se a inspecao mostrar dados mais antigos.

### 5. GitHub Actions

Em **Settings > Secrets and variables > Actions** do repo, adicione:
- `PORTAL_TRANSPARENCIA_TOKEN`
- `SUPABASE_URL`
- `SUPABASE_SERVICE_KEY`

E opcionalmente a variable `ANO_INICIO` (Settings > ... > Variables) se
quiser rodar o backfill manual (workflow `Backfill historico de emendas`)
direto pelo GitHub em vez de local.

O sync diario (`.github/workflows/sync_diario.yml`) ja fica agendado
automaticamente assim que o workflow estiver no repo -- não precisa de
acao manual, so os secrets acima configurados.

### 6. Deploy do frontend no Vercel

1. Importe o repositorio no Vercel.
2. Configure o **Root Directory** do projeto Vercel como `frontend`.
3. Copie `frontend/config.example.js` para `frontend/config.js` (local) e
   preencha com a Project URL + anon key do Supabase. Para o deploy, suba
   esse `config.js` direto no Vercel (via git, num commit separado, ja que
   ele fica no `.gitignore` local por seguranca de nao versionar por
   engano antes de confirmar que a anon key esta correta) -- ou, mais
   simples, remova `frontend/config.js` do `.gitignore` quando for
   commitar essa configuracao, ja que a anon key e segura de expor
   publicamente.
4. Deploy. Sem build step (HTML/JS puro).

## Rodando os testes

```bash
pytest
```
