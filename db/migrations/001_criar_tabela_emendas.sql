-- Rodar no SQL Editor do Supabase (ou via `supabase db push` se usar a CLI).
-- Migration numerada: qualquer mudanca de schema futura entra como 002_..., 003_..., nunca ALTER TABLE solto.

create table if not exists emendas (
    id bigserial primary key,
    codigo_emenda text not null,
    numero_emenda text,
    ano integer not null,
    nome_autor text,
    tipo_emenda text,
    funcao text,
    subfuncao text,
    programa text,
    acao text,
    valor_empenhado numeric,
    valor_liquidado numeric,
    valor_pago numeric,
    -- resposta crua da API, preservada por completo: protege contra campo que a gente
    -- ainda nao mapeou ou que a API renomeou entre versoes.
    dados_brutos jsonb not null,
    atualizado_em timestamptz not null default now(),
    unique (codigo_emenda, ano)
);

create index if not exists idx_emendas_ano on emendas (ano);
create index if not exists idx_emendas_autor on emendas (nome_autor);
create index if not exists idx_emendas_funcao on emendas (funcao);

alter table emendas enable row level security;

-- Leitura publica (o frontend usa a chave anon, que e publica por design no Supabase;
-- RLS e quem garante que so leitura e permitida). Escrita so acontece via service_role
-- key (GitHub Actions), que ignora RLS por padrao -- por isso nao ha policy de insert/update.
create policy "leitura_publica_emendas"
    on emendas for select
    using (true);
