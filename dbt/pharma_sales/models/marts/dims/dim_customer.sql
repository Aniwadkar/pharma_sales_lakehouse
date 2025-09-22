{{ config(materialized='table') }}

with src as (
  select distinct
    customer_name,
    city,
    country,
    latitude,
    longitude,
    channel,
    sub_channel,
    manager,
    sales_team
  from {{ ref('stg_sales_raw') }}
)

select
  {{ dbt_utils.generate_surrogate_key(['customer_name','city','country']) }} as customer_id,
  customer_name,
  city,
  country,
  latitude,
  longitude,
  channel,
  sub_channel,
  manager,
  sales_team
from src
