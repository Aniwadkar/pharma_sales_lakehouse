CREATE SCHEMA IF NOT EXISTS stg;

CREATE TABLE IF NOT EXISTS stg.stg_sales_raw (
  order_id     bigint,
  product_id   bigint,
  quantity     bigint,
  price        numeric(12,2),
  order_ts     timestamp,
  _file_name   text,
  _ingested_at timestamp
);
