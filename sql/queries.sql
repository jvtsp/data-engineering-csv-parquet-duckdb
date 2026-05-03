
-- Ajuste nomes de colunas conforme seu dataset.
-- Exemplo: NYC Yellow Taxi: tpep_pickup_datetime, passenger_count, trip_distance, total_amount

.timer on

-- Q1: Contagem por passenger_count no mês
SELECT passenger_count, COUNT(*) AS trips
FROM read_csv('data/raw/*.csv', AUTO_DETECT=TRUE)
WHERE date_trunc('month', tpep_pickup_datetime) = date_trunc('month', tpep_pickup_datetime)
GROUP BY 1
ORDER BY 2 DESC;

-- Q1 (Parquet)
SELECT passenger_count, COUNT(*) AS trips
FROM parquet_scan('data/curated/*/*.parquet')
GROUP BY 1
ORDER BY 2 DESC;

-- Q2: Percentil 90 de distância
SELECT approx_quantile(trip_distance, 0.90) AS p90_distance
FROM read_csv('data/raw/*.csv', AUTO_DETECT=TRUE);

SELECT approx_quantile(trip_distance, 0.90) AS p90_distance
FROM parquet_scan('data/curated/*/*.parquet');

-- Q3: Janela 7 dias de receita (ajuste colunas)
WITH base AS (
  SELECT
    date_trunc('day', tpep_pickup_datetime) AS day,
    vendorid,
    total_amount
  FROM parquet_scan('data/curated/*/*.parquet')
)
SELECT
  vendorid,
  day,
  SUM(total_amount) AS revenue,
  SUM(SUM(total_amount)) OVER (
    PARTITION BY vendorid ORDER BY day
    ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
  ) AS revenue_7d
FROM base
GROUP BY vendorid, day
ORDER BY vendorid, day;
