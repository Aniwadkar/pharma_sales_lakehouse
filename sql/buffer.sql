CREATE SCHEMA IF NOT EXISTS stg;

CREATE TABLE IF NOT EXISTS stg.stg_sales_raw_load (
  order_id_text   text,
  product_id_text text,
  quantity_text   text,
  price_text      text,
  order_ts_text   text,
  _file_name      text,
  _ingested_at    timestamp DEFAULT now()
);
