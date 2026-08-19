-- Rodar no SQL Editor do Supabase depois da 001.
--
-- codigoEmenda NAO e uma chave natural confiavel: se repete varias vezes por
-- ano em emendas de relator-geral ("REL. GERAL") e em linhas sem
-- identificacao ("S/I"), inclusive colidindo com localidade/funcao/subfuncao
-- iguais em alguns casos (verificado contra o ano de 2016: 15 colisoes em
-- 7988 linhas mesmo na chave composta). Por isso o ETL passou a substituir
-- o ano inteiro a cada importacao (delete + insert) em vez de upsert por
-- chave -- essa constraint so atrapalharia o insert.

alter table emendas drop constraint if exists emendas_codigo_emenda_ano_key;
