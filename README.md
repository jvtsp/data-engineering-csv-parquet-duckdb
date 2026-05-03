# DuckDB Parquet Data Pipeline

Minimal data engineering pipeline using CSV, Parquet, DuckDB and SQL benchmarks.

PT-BR: pipeline simples para demonstrar conversao de dados, consultas SQL locais e comparacao CSV vs Parquet.

## Overview

This project demonstrates a small but professional data engineering workflow: ingest CSV data, convert it to Parquet, query it with DuckDB and collect basic performance/size metrics.

## Stack

- Python
- DuckDB
- Parquet
- SQL
- Makefile automation

## Architecture

- `src/` contains pipeline code.
- `sql/` contains query examples.
- `data/` stores local sample data and generated outputs.
- `docs/` captures notes and benchmark results.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
make
```

## Usage

Run the pipeline, compare CSV and Parquet outputs, and execute the DuckDB SQL queries to collect metrics.

## Project Status

`active` / `portfolio`

This is a primary portfolio project for data engineering fundamentals and reproducible local analytics.

## Roadmap

- Add benchmark summary table.
- Add automated validation for output files.
- Add a small data-quality report.
