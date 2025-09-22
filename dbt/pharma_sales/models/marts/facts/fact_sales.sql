{{ config(materialized='table') }}

with src as (
  select * from {{ ref('stg_sales_raw') }}
),
joined as (
  select
    {{ dbt_utils.generate_surrogate_key(['product_name','product_class']) }} as product_id,
    {{ dbt_utils.generate_surrogate_key(['customer_name','city','country']) }} as customer_id,
    {{ dbt_utils.generate_surrogate_key(['year','month']) }} as date_id,
    round(quantity::numeric)::bigint as quantity,
    sales::numeric as sales_amount,
    price::numeric as unit_price
  from src
)

select * from joined
