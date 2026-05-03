
# Week 1 — Pipeline Mínimo Viável (CSV → Parquet + DuckDB)

> Starter gerado em 2025-08-19.

## Objetivos
1. Comparar desempenho e tamanho entre CSV e Parquet.
2. Criar um pipeline mínimo em Python que:
   - lê dados brutos (`data/raw/`),
   - faz limpeza básica,
   - grava Parquet particionado por ano/mês em `data/curated/`,
   - gera um dicionário de dados em `docs/data_dictionary.md`,
   - consulta com DuckDB (SQL) e mede tempos.

## Como usar
1. Crie e ative o ambiente:
   ```bash
   make setup
   ```
2. Coloque um ou mais arquivos CSV de um mesmo esquema em `data/raw/` (ex: `yellow_tripdata_2019-01.csv`).
3. Rode o pipeline:
   ```bash
   make run
   ```
4. Gere apenas o dicionário de dados (opcional):
   ```bash
   make dict
   ```
5. Execute as consultas SQL de exemplo:
   ```bash
   duckdb -noheader -cmd ".read sql/queries.sql"
   ```

## Métricas a coletar para o relatório (adicione no README ao final)
- Tamanho de disco CSV vs Parquet.
- Tempo de read (CSV) vs read (Parquet) no DuckDB.
- Tempo das 3 queries de exemplo (em `sql/queries.sql`) para cada formato.
- *Insights* (ex.: cardinalidade, nulos, distribuições).

## Estrutura
```
.
├── data
│   ├── curated/   # Parquet particionado
│   ├── gold/      # Agregações finais (se usar)
│   └── raw/       # Solte seus CSVs aqui
├── docs/
│   └── data_dictionary.md
├── sql/
│   └── queries.sql
├── src/
│   └── etl_minimo.py
├── .gitignore
├── Makefile
└── requirements.txt
```
