{{ config(materialized='table') }}

with src as (
  select distinct
    product_name,
    product_class
  from {{ ref('stg_sales_raw') }}
)

select
  {{ dbt_utils.generate_surrogate_key(['product_name','product_class']) }} as product_id,
  product_name,
  product_class
from src
